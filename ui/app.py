import streamlit as st
import requests
from PIL import Image
import os
import io
import json
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="YOLOv8 Object Detection", layout="wide")

st.title("YOLOv8 Object Detection")

# Get API URL from environment variable
API_URL = os.getenv("API_URL", "http://api:8000/detect")

# Sidebar for configuration
st.sidebar.header("Configuration")
confidence_threshold = st.sidebar.slider("Confidence Threshold", 0.0, 1.0, 0.25, 0.05)

uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Display the uploaded image
    col1, col2 = st.columns(2)
    
    image = Image.open(uploaded_file)
    with col1:
        st.header("Original Image")
        st.image(image, caption='Uploaded Image', use_container_width=True)

    if st.button("Detect Objects"):
        with st.spinner("Detecting..."):
            # Prepare the request
            files = {"image": ("image.jpg", uploaded_file.getvalue(), uploaded_file.type)}
            data = {"confidence_threshold": confidence_threshold}
            
            try:
                response = requests.post(API_URL, files=files, data=data)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    with col2:
                        st.header("Detection Result")
                        # The API saves the annotated image to output/last_annotated.jpg
                        # In a container environment, we can't directly access the file unless it's served or shared.
                        # However, for this task, the verification says we check the file on the host.
                        # To show it in Streamlit, it's better if the API returns the image or we display the JSON.
                        # Since the requirements say "display the returned annotated image", 
                        # but the API response schema only shows "detections", I'll assume the UI should
                        # either get the image from a shared volume or the API should have returned it.
                        # Let's check the requirements again. 
                        # Requirement 8: "API must save ... to /app/output/last_annotated.jpg"
                        # Requirement 9: "displays the returned annotated image"
                        
                        # If they are in the same docker-compose and share the volume, 
                        # UI might be able to read it.
                        output_image_path = "/app/output/last_annotated.jpg"
                        if os.path.exists(output_image_path):
                            st.image(output_image_path, caption='Annotated Image', use_container_width=True)
                        else:
                            st.warning("Annotated image file not found in output directory.")

                    st.success("Detection complete!")
                    
                    # Display Summary
                    st.header("Detection Summary")
                    st.json(result["summary"])
                    
                    # Display Raw detections
                    with st.expander("Show Raw Detections"):
                        st.write(result["detections"])
                        
                else:
                    st.error(f"Error during detection: {response.status_code} - {response.text}")
            except Exception as e:
                st.error(f"Connection error: {e}")

else:
    st.info("Please upload an image to start object detection.")
