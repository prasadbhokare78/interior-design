import { useState } from "react";
import axios from "axios";
import './DesignForm.css'
import designImage from '../assets/design.png'

export default function DesignForm() {
  const [form, setForm] = useState({
    room_length: "",
    room_breadth: "",
    room_type: "",
    adjective: "",
    style: "",
    primary_color: "",
    wood_finish: "",
    wall_color: "",
    tile_type: "",
    num_images: "",
    additional_prompt: "",
  });
  const [loading, setLoading] = useState(false);
  const [imageLoading, setImageLoading] = useState(false);
  const [imageUrl, setImageUrl] = useState(""); 
  const [s3Url, setS3Url] = useState(""); // Add state for s3_url
  const [downloading, setDownloading] = useState(false);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const id = localStorage.getItem("id"); // Retrieve token from local storage
      const username = localStorage.getItem("username");
      console.log(id, username);
      const requestBody = {
        ...form,
        id: parseInt(id), // Include `id` in the request body
        username: username, // Include `username` in the request body
      };
      const response = await axios.post(
        "http://localhost:8004/generate-design",
        requestBody, // Send the updated request body
        {
          headers: {
            id: id, // Pass `id` as a header
            username: username, // Pass `username` as a header
          },
        }
      );
      setImageUrl(response.data.url); // Set the image URL from the response
      setS3Url(response.data.s3_url); // Store s3_url from response
      setImageLoading(true);
    } catch (error) {
      alert("Error: " + error.response?.data?.message || "Failed to generate.");
    } finally {
      setLoading(false);
    }
  };

  const handleImageLoad = () => {
    setImageLoading(false);
  };

  const handleDownload = async () => {
    try {
      setDownloading(true);
      const response = await axios({
        url: `http://localhost:8004/download-image`,
        method: 'POST',
        responseType: 'blob',
        data: {
          imageUrl: s3Url,
          fileName: form.room_type
        }
      });

      const blob = new Blob([response.data], { type: 'image/png' });
      const downloadUrl = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.download = `interior-design-${form.room_type}.png`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(downloadUrl);
    } catch (error) {
      console.error('Error downloading image:', error);
      alert('Failed to download image. Please try again.');
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="design-auth-form">
      <h2 className="design-title">
        Generate Interior Design
      </h2>
      <form onSubmit={handleSubmit}>
        {Object.keys(form).map((key) => (
          <div key={key} className="design-form-row">
            <div className="design-label-container">
              <label className="design-input-label">
                {key.replace(/_/g, " ").toUpperCase()}
              </label>
            </div>
            <div className="design-input-container">
              <input
                name={key}
                className="design-input-element"
                placeholder={key.replace(/_/g, " ")}
                value={form[key]}
                onChange={handleChange}
              />
            </div>
          </div>
        ))}
        <div>
          <button
            type="submit"
            className="design-submit-button"
            disabled={loading}
          >
            {loading ? "Generating..." : "Generate Design"}
          </button>
        </div>
      </form>
      {imageUrl && (
        <div>
          <div className={`${imageLoading ? 'design-image-loading' : ''}`}>
            <img 
              className="design-image-element" 
              src={imageUrl} 
              alt="Generated Design"
              onLoad={handleImageLoad}
              onError={handleImageLoad}
            />
          </div>
          <button
            onClick={handleDownload}
            className="design-download-button"
            disabled={downloading}
          >
            {downloading ? "Downloading..." : "Download Design"}
          </button>
        </div>
      )}
    </div>
  );
}
