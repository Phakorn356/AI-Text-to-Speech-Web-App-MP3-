# ✨ AI Text-to-Speech Web App (MP3)

This project is a simple web application built with Python Flask to convert text into an MP3 audio file. It utilizes the Google Text-to-Speech (gTTS) service and can handle long texts by splitting them into chunks and combining the audio files.

---

## 🖼️ Preview
<img width="1701" height="819" alt="image" src="https://github.com/user-attachments/assets/94dd7bb1-0664-4630-8744-cb2ce685cb34" />
<img width="1676" height="821" alt="image" src="https://github.com/user-attachments/assets/de1a7262-845f-4ad9-8a5e-91db23e05eab" />
<img width="1680" height="846" alt="image" src="https://github.com/user-attachments/assets/2fd85fc7-d977-4e44-ad86-ec49c1c3fe42" />

Result
[e2d4f488-41a6-4be4-b8f7-42dbeb96c1c4.mp3](https://github.com/user-attachments/files/21789891/e2d4f488-41a6-4be4-b8f7-42dbeb96c1c4.mp3)

---

## 🚀 Features

- ✅ Converts long texts into a single MP3 file
- ✅ Supports both Thai and English languages
- ✅ Allows for adjusting speech playback speed
- 🖥️ Runs locally on your machine

---

## 🔧 Technologies

- Python
- Flask
- gTTS (Google Text-to-Speech)
- pydub
- HTML, CSS, JavaScript

---

## 📦 Installation and Usage

1. Install Python and Required Libraries
You must have Python installed. Then, use pip to install the necessary libraries:

      pip install Flask gTTS pydub

2. Install FFmpeg
This project uses pydub to handle audio files, which requires FFmpeg to function.
  - On Windows: Download FFmpeg and set the Environment Variables Path to point to the /bin folder.
  - On macOS: Install with Homebrew using the command: brew install ffmpeg

3. Run the Web Application
  - Save the provided code in a file named app.py.
  - Open your Terminal or Command Prompt in the project folder and run the command:

      python app.py

  - Open your web browser and navigate to http://127.0.0.1:5000 to start using the app.

4. How to Use
Enter the desired text into the text box.
Click the "Create MP3 Audio" button.

Wait for a moment while the audio is being processed, then click "Download MP3" to save the file.
---

