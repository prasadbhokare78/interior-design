import React, { useState, useMemo } from "react";
import axios from "axios";
import './HomeElement.css';

export default function HomeElement() {
    const [designs, setDesigns] = useState([]);
    const [originalDesigns, setOriginalDesigns] = useState([]); // Store original data
    const [selectedDate, setSelectedDate] = useState("");
    const [downloadingIds, setDownloadingIds] = useState(new Set());
    const [loadingImages, setLoadingImages] = useState(new Set());

    const fetchDesigns = async () => {
        const id = localStorage.getItem('id');
        // Add validation for id
        if (!id) {
            console.error('User ID not found in localStorage');
            return;
        }

        try {
            const response = await axios.get(`http://localhost:8004/get-all-designs?id=${id}`);
            if (response.data && response.data.data) {
                const formattedDesigns = response.data.data.map(design => ({
                    id: design.id,
                    prompt: design.prompt,
                    s3_url: design.s3_url,
                    created_at: new Date(design.created_at).toLocaleDateString(),
                }));
                setDesigns(formattedDesigns);
                setOriginalDesigns(formattedDesigns);
            }
        } catch (error) {
            console.error('Error fetching designs:', error);
        }
    };

    const handleDateChange = (e) => {
        const date = e.target.value;
        setSelectedDate(date);
        if (!date) {
            setDesigns(originalDesigns); // Reset to show all designs
            return;
        }
        const filteredDesigns = originalDesigns.filter(design => design.created_at === date);
        setDesigns(filteredDesigns);
    };

    const handleDownload = async (imageUrl, prompt, designId) => {
        try {
            setDownloadingIds(prev => new Set([...prev, designId]));
            
            if (!imageUrl) {
                console.error('Invalid image URL');
                return;
            }

            // Use backend as proxy for downloading
            const response = await axios({
                url: `http://localhost:8004/download-image`,
                method: 'POST',
                responseType: 'blob',
                data: {
                    imageUrl: imageUrl,
                    fileName: prompt
                }
            });

            // Create blob and download
            const blob = new Blob([response.data], { type: 'image/png' });
            const downloadUrl = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = downloadUrl;
            link.download = `interior-design-${prompt.slice(0, 20)}.png`;
            document.body.appendChild(link);
            link.click();
            
            // Cleanup
            document.body.removeChild(link);
            window.URL.revokeObjectURL(downloadUrl);
        } catch (error) {
            console.error('Error downloading image:', error);
            alert('Failed to download image. Please try again.');
        } finally {
            setDownloadingIds(prev => {
                const newSet = new Set(prev);
                newSet.delete(designId);
                return newSet;
            });
        }
    };

    const handleImageLoad = (designId) => {
        setLoadingImages(prev => {
            const newSet = new Set(prev);
            newSet.delete(designId);
            return newSet;
        });
    };

    // Get unique dates from original designs
    const availableDates = useMemo(() => {
        const dates = [...new Set(originalDesigns.map(design => design.created_at))];
        return dates.sort().reverse();
    }, [originalDesigns]);

    return (
        <div className="home-home-container">
            <h1>Welcome to InteriorAI</h1>
            <p>Explore our features and generate your dream designs!</p>
            <div className="home-controls-container">
                <button onClick={fetchDesigns} className="home-submit-button">
                    Fetch Designs
                </button>
                {availableDates.length > 0 && (
                    <>
                        <select
                            value={selectedDate}
                            onChange={handleDateChange}
                            className="home-input-element"
                        >
                            <option value="">Select Date</option>
                            {availableDates.map(date => (
                                <option key={date} value={date}>{date}</option>
                            ))}
                        </select>
                    </>
                )}
            </div>
            {designs.length > 0 && (
                <div className="home-designs-container">
                    {designs.map((design) => (
                        <div key={design.id} className="home-design-item">
                            <div className={`${loadingImages.has(design.id) ? 'home-image-loading' : ''}`}>
                                <img 
                                    src={design.s3_url} 
                                    className="home-image-element" 
                                    alt={`Design ${design.id}`}
                                    onLoad={() => handleImageLoad(design.id)}
                                    onError={() => handleImageLoad(design.id)}
                                />
                            </div>
                            <p className="home-design-prompt">{design.prompt}</p>
                            <p className="home-design-date">Created: {design.created_at}</p>
                            <button 
                                className={`home-download-button ${downloadingIds.has(design.id) ? 'downloading' : ''}`}
                                onClick={() => handleDownload(design.s3_url, design.prompt, design.id)}
                                disabled={downloadingIds.has(design.id)}
                            >
                                {downloadingIds.has(design.id) ? 'Downloading...' : 'Download Image'}
                            </button>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}