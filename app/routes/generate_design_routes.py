from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user_auth import UserAuth
from app.models.generated_image import GeneratedImageCreateSchema, GeneratedImage, GeneratedImageGetAllResponse, GeneratedImageGetAllSchema
from app.config import Configuration
from fastapi import APIRouter, Depends, HTTPException, Request, Header
from datetime import datetime
from typing import List, Annotated
import logging
import fal_client  
import requests  
import boto3  
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from app.auth import auth_current_user, authenticate_user
from sqlalchemy import func
from fastapi.responses import StreamingResponse
import io


logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)

user_dependency = Annotated[dict, Depends(auth_current_user)]

FAL_KEY = Configuration.FAL_KEY
if not FAL_KEY:
    raise ValueError("Missing Hugging Face API Key in environment variables.")


S3_BUCKET_NAME = Configuration.S3_BUCKET_NAME
AWS_REGION = Configuration.AWS_REGION
s3_client = boto3.client(
    "s3",
    aws_access_key_id=Configuration.AWS_ACCESS_KEY,
    aws_secret_access_key=Configuration.AWS_SECRET_KEY,
    region_name=AWS_REGION,
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Validate the token and retrieve the current user."""
    try:
        payload = jwt.decode(token, Configuration.SECRET_KEY, algorithms=["HS256"])
        user_id = payload.get("user_id")
        username = payload.get("username")
        if not user_id or not username:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        user = db.query(UserAuth).filter(UserAuth.id == user_id).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    

async def get_s3_folder_path(user_id: int, username: str) -> str:
    """Get or create the S3 folder path dynamically based on user_id and username."""
    
    folder_name = f"{user_id}_{username.lower().replace(' ', '_')}"
    today_date = datetime.now().strftime("%d-%m-%Y")
    folder_path = f"{folder_name}/{today_date}"

    try:
        logger.debug(f"Checking if folder exists in S3: Bucket={S3_BUCKET_NAME}, Key={folder_path}/")
        s3_client.head_object(Bucket=S3_BUCKET_NAME, Key=f"{folder_path}/")
    except s3_client.exceptions.ClientError as e:
        error_code = e.response['Error']['Code']
        logger.debug(f"S3 ClientError occurred: {e.response}")
        if error_code == "404":
            logger.debug(f"Folder does not exist. Creating folder: {folder_path}/")
            try:
                s3_client.put_object(Bucket=S3_BUCKET_NAME, Key=f"{folder_path}/")
            except Exception as create_error:
                logger.error(f"Error creating folder in S3: {str(create_error)}")
                raise RuntimeError("Failed to create folder in S3.")
        else:
            logger.error(f"Error checking or creating folder in S3: {str(e)}")
            raise RuntimeError("Failed to create folder in S3.")
    except Exception as e:
        logger.error(f"Unexpected error while accessing S3: {str(e)}")
        raise RuntimeError("Unexpected error while accessing S3.")

    logger.debug(f"Folder path resolved: {folder_path}")
    return folder_path


async def upload_to_s3(image_bytes: bytes, filename: str, folder_path: str) -> str:
    """Upload the image to an S3 bucket and return the S3 URL."""
    try:
        s3_key = f"{folder_path}/{filename}"
        s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=s3_key,
            Body=image_bytes,
            ContentType="image/png",
        )
        s3_url = f"https://{S3_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{s3_key}"
        return s3_url
    except Exception as e:
        logger.error(f"Failed to upload image to S3: {str(e)}")
        raise RuntimeError("Failed to upload image to S3.")
    

async def process_design(
    room_length: str,
    room_breadth: str,
    room_type: str,
    adjective: str,
    style: str,
    primary_color: str,
    wood_finish: str,
    wall_color: str,
    tile_type: str,
    num_images: int,
    additional_prompt: str,
    user_id: int,
    username: str,
    db: Session
) -> List[str]:
    """Generate design images using fal_client and upload them to S3."""
    saved_paths = []
    prompt_template = (
        f"A {adjective} {room_type} with dimensions {room_length}x{room_breadth} feet, "
        f"featuring a {style} aesthetic. The room has {primary_color} as its primary color, "
        f"{wood_finish} wood finish, {wall_color} walls, and {tile_type} tiles. "
        f"{additional_prompt}"
    )

    # Get or create the S3 folder path dynamically
    folder_path = await get_s3_folder_path(user_id, username)

    for i in range(num_images):
        prompt = f"{prompt_template} (Variation {i+1})"
        print(f"Prompt: {prompt}")  
        try:
            handler = await fal_client.submit_async(
                "fal-ai/flux/schnell",
                arguments={"prompt": prompt},
            )

            async for event in handler.iter_events(with_logs=True):
                logger.info(event)

            result = await handler.get()
            images = result.get("images")  
            if not images or not images[0].get("url"):
                raise RuntimeError("No valid image URL returned from fal_client.")

            # Fetch the image content from the URL
            image_url = images[0]["url"]
            GenerateDesignRoutes.fal_url = image_url
            response = requests.get(image_url)
            response.raise_for_status()

            # Upload the image to S3
            filename = f"text2image_{i+1}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.png"
            s3_url = await upload_to_s3(response.content, filename, folder_path)

            # Insert entry into the database
            generated_image = GeneratedImage(
                user_id=user_id,
                prompt=prompt,
                s3_url=s3_url,
                fal_url=image_url,
                created_at=datetime.utcnow(),
            )
            db.add(generated_image)
            db.commit()

            saved_paths.append(s3_url)
        except Exception as e:
            logger.error(f"Image generation failed for prompt '{prompt}': {str(e)}")
            raise RuntimeError(f"Image generation failed: {str(e)}")
    return saved_paths

class GenerateDesignRoutes:
    fal_url = ""
    router = APIRouter()

    @staticmethod
    @router.post('/generate-design')
    async def generate_design(
        request: GeneratedImageCreateSchema,  # Validate request body using schema
        id: str = Header(...),  # Extract `id` from headers
        username: str = Header(...),  # Extract `username` from headers
        db: Session = Depends(get_db)
    ):
        """API endpoint to generate design images."""
        try:
            logger.info(f"Request Body: {request.dict()}")  # Log the request body
            logger.info(f"Headers: id={id}, username={username}")  # Log the headers
            # Process the design using the provided data
            saved_paths = await process_design(
                room_length=request.room_length,
                room_breadth=request.room_breadth,
                room_type=request.room_type,
                adjective=request.adjective,
                style=request.style,
                primary_color=request.primary_color,
                wood_finish=request.wood_finish,
                wall_color=request.wall_color,
                tile_type=request.tile_type,
                num_images=request.num_images,
                additional_prompt=request.additional_prompt,
                user_id=int(id),  # Convert `id` to integer
                username=username,
                db=db
            )
            return {
                "message": f"Design Created Successfully. Saved {len(saved_paths)} image(s) at: {saved_paths}",
                "url": GenerateDesignRoutes.fal_url,
                "s3_url": saved_paths[0] if saved_paths else None,  # Add s3_url to response
                "status_code": 200
            }
        except RuntimeError as e:
            return {
                "message": str(e),
                "status_code": 500
            }
        except Exception as e:
            return {
                "message": f"An unexpected error occurred: {str(e)}",
                "status_code": 500
            }
        
    # response_model=GeneratedImageGetAllResponse
    @staticmethod
    @router.get('/get-all-designs')
    def get_all_designs(id: str, db: Session = Depends(get_db)):
        try: 
            # Convert id to integer and handle null/invalid values
            try:
                user_id = int(id)
                if user_id <= 0:
                    raise ValueError("Invalid user ID")
            except (ValueError, TypeError):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid user ID provided"
                )

            # Query the database with the validated user_id
            designs = db.query(GeneratedImage).filter(
                GeneratedImage.user_id == user_id
            ).order_by(GeneratedImage.created_at.desc()).all()

            return {
                'data': designs,
                'status': 200
            }
        except HTTPException as he:
            raise he
        except Exception as e:
            return {
                "message": f"An unexpected error occurred: {str(e)}",
                "status_code": 500
            }

    @staticmethod
    @router.post("/download-image")
    async def download_image(request: Request):
        try:
            # Get request body
            body = await request.json()
            image_url = body.get("imageUrl")
            file_name = body.get("fileName", "interior-design")

            if not image_url:
                raise HTTPException(status_code=400, detail="Image URL is required")

            # Download the image from S3
            response = requests.get(image_url)
            response.raise_for_status()

            # Create an in-memory bytes buffer
            image_bytes = io.BytesIO(response.content)
            
            # Return the image as a downloadable file
            return StreamingResponse(
                image_bytes,
                media_type="image/png",
                headers={
                    "Content-Disposition": f'attachment; filename="{file_name}.png"'
                }
            )

        except requests.RequestException as e:
            raise HTTPException(status_code=500, detail=f"Failed to download image: {str(e)}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")
