# ก่อนรันโค้ดนี้ ต้องติดตั้งไลบรารีที่จำเป็นก่อนด้วยคำสั่ง:
# pip install Flask gTTS pydub
# และต้องติดตั้ง FFmpeg ด้วย
# (บน Windows ให้ดาวน์โหลดและเพิ่ม FFmpeg ใน PATH, บน macOS ใช้ 'brew install ffmpeg')

from flask import Flask, request, send_file, render_template_string
from gtts import gTTS
import os
import uuid
import threading
import time
import re
from pydub import AudioSegment
from pydub.exceptions import CouldntEncodeError, CouldntDecodeError

app = Flask(__name__)

# HTML และ JavaScript สำหรับหน้าเว็บ
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>สร้าง MP3 ด้วย AI</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body {
            font-family: 'Inter', sans-serif;
            background-color: #f3f4f6;
        }
        .container {
            max-width: 800px;
        }
    </style>
</head>
<body class="bg-gray-100 flex items-center justify-center min-h-screen">
    <div class="container mx-auto p-8 bg-white rounded-xl shadow-lg">
        <h1 class="text-3xl font-bold text-center mb-6 text-gray-800">เครื่องมือสร้างเสียง MP3</h1>
        <p class="text-center text-gray-600 mb-8">ใส่ข้อความที่คุณต้องการแปลงเป็นเสียง ผู้หญิงจะพูดให้คุณเอง!</p>

        <form id="ttsForm" class="flex flex-col space-y-4">
            <textarea
                id="textInput"
                name="text_input"
                class="w-full p-4 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 transition duration-300"
                rows="10"
                placeholder="ใส่ข้อความได้เลย (รองรับข้อความยาวๆ)"
            ></textarea>
            
            <button
                type="submit"
                id="generateButton"
                class="w-full bg-blue-600 text-white font-semibold py-3 rounded-lg shadow-md hover:bg-blue-700 transition duration-300 transform hover:scale-105 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50"
            >
                สร้างเสียง MP3
            </button>
        </form>

        <div id="loading" class="mt-8 text-center hidden">
            <div class="flex items-center justify-center space-x-2">
                <div class="animate-spin rounded-full h-6 w-6 border-2 border-blue-500 border-t-transparent"></div>
                <p class="text-lg text-gray-700">กำลังสร้างไฟล์เสียง... กรุณารอสักครู่</p>
            </div>
        </div>

        <div id="result" class="mt-8 text-center hidden">
            <p class="text-lg text-gray-700 mb-4">สร้างไฟล์เสียงเสร็จแล้ว!</p>
            <a
                id="downloadLink"
                href="#"
                class="inline-block bg-green-500 text-white font-semibold py-3 px-8 rounded-lg shadow-md hover:bg-green-600 transition duration-300 transform hover:scale-105 focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-opacity-50"
            >
                ดาวน์โหลด MP3
            </a>
        </div>

        <div id="error" class="mt-8 text-center hidden">
            <p class="text-red-600 font-semibold">เกิดข้อผิดพลาดในการสร้างไฟล์เสียง กรุณาลองใหม่อีกครั้ง</p>
            <p id="errorMessage" class="text-red-500 text-sm mt-2"></p>
        </div>
    </div>

    <script>
        document.getElementById('ttsForm').addEventListener('submit', async function(event) {
            event.preventDefault(); // ป้องกันการรีโหลดหน้าเว็บ

            const textInput = document.getElementById('textInput').value;
            const loadingDiv = document.getElementById('loading');
            const resultDiv = document.getElementById('result');
            const errorDiv = document.getElementById('error');
            const errorMessageElem = document.getElementById('errorMessage');
            const generateButton = document.getElementById('generateButton');

            // ซ่อนผลลัพธ์เก่าและแสดงสถานะกำลังโหลด
            resultDiv.classList.add('hidden');
            errorDiv.classList.add('hidden');
            loadingDiv.classList.remove('hidden');
            generateButton.disabled = true; // ปิดปุ่มระหว่างรอ

            try {
                // ส่งข้อความไปยังเซิร์ฟเวอร์
                const response = await fetch('/generate', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ text: textInput })
                });

                if (response.ok) {
                    const blob = await response.blob();
                    const url = URL.createObjectURL(blob);
                    
                    const downloadLink = document.getElementById('downloadLink');
                    downloadLink.href = url;
                    
                    // แสดงผลลัพธ์และปุ่มดาวน์โหลด
                    loadingDiv.classList.add('hidden');
                    resultDiv.classList.remove('hidden');
                } else {
                    const errorJson = await response.json();
                    throw new Error(errorJson.error || 'Server response was not ok');
                }
            } catch (error) {
                console.error('Error:', error);
                loadingDiv.classList.add('hidden');
                errorDiv.classList.remove('hidden');
                errorMessageElem.textContent = error.message;
            } finally {
                generateButton.disabled = false; // เปิดใช้งานปุ่มอีกครั้ง
            }
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

# กำหนดเส้นทางสำหรับการสร้างไฟล์เสียง
@app.route('/generate', methods=['POST'])
def generate_audio():
    data = request.json
    text_input = data.get('text')
    
    if not text_input:
        return {"error": "ไม่พบข้อความ"}, 400

    temp_audio_files = []
    final_file_path = None
    try:
        # แบ่งข้อความยาวๆ เป็นส่วนย่อยๆ ด้วยเครื่องหมายวรรคตอน
        text_chunks = re.split(r'(?<=[.!?])\s+', text_input)
        if not text_chunks:
            return {"error": "ข้อความที่ใส่ไม่ถูกต้อง"}, 400
        
        # กำหนดความเร็วที่ต้องการ (ค่า default ของ gTTS คือ 1.0)
        tts_speed = 1.2
        
        for i, chunk in enumerate(text_chunks):
            if chunk.strip():
                # ตรวจสอบว่าข้อความเป็นภาษาอังกฤษหรือไม่
                is_english = re.search(r'[a-zA-Z]', chunk)
                lang_code = 'en' if is_english else 'th'
                
                tts = gTTS(text=chunk.strip(), lang=lang_code, slow=False)
                
                temp_file = f'temp_chunk_{i}_{uuid.uuid4()}.mp3'
                tts.save(temp_file)
                temp_audio_files.append(temp_file)

        # ตรวจสอบว่ามีไฟล์เสียงที่สร้างขึ้นมาหรือไม่
        if not temp_audio_files:
            return {"error": "ไม่สามารถสร้างไฟล์เสียงชั่วคราวได้"}, 500

        # รวมไฟล์เสียงทั้งหมดเข้าด้วยกัน
        final_audio = AudioSegment.empty()
        for file in temp_audio_files:
            try:
                audio_segment = AudioSegment.from_mp3(file)
                # ปรับความเร็วเสียงตามค่าที่กำหนด
                audio_segment = audio_segment.speedup(playback_speed=tts_speed)
                final_audio += audio_segment
            except (CouldntDecodeError, CouldntEncodeError) as e:
                # ถ้า pydub มีปัญหา แสดงว่า FFmpeg ทำงานไม่ได้
                raise RuntimeError(f"FFmpeg อาจไม่ได้ติดตั้งหรือตั้งค่า Path ไม่ถูกต้อง: {e}")

        # ตั้งชื่อไฟล์ .mp3 สุดท้าย
        final_file_path = f'final_audio_{uuid.uuid4()}.mp3'
        final_audio.export(final_file_path, format="mp3")

        # ส่งไฟล์เสียงให้ดาวน์โหลด
        response = send_file(final_file_path, as_attachment=True, download_name="generated_audio.mp3")
        
        return response
    except RuntimeError as e:
        # ส่งข้อความข้อผิดพลาดที่เกิดขึ้น
        return {"error": str(e)}, 500
    except Exception as e:
        print(f"เกิดข้อผิดพลาด: {e}")
        return {"error": "เกิดข้อผิดพลาดที่ไม่คาดคิดในการสร้างไฟล์เสียง"}, 500
    finally:
        # ลบไฟล์ชั่วคราวทั้งหมดหลังจากส่งแล้ว
        all_files_to_delete = temp_audio_files + [final_file_path] if final_file_path else temp_audio_files
        threading.Thread(target=delete_temp_files, args=(all_files_to_delete,)).start()

# ฟังก์ชันสำหรับลบไฟล์ชั่วคราว
def delete_temp_files(file_paths, delay=5):
    """ลบไฟล์หลังจากผ่านไปแล้วตามเวลาที่กำหนด"""
    time.sleep(delay)
    for file_path in file_paths:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
            print(f"ลบไฟล์ชั่วคราว: {file_path}")

if __name__ == '__main__':
    # รันเซิร์ฟเวอร์ในโหมดดีบักเพื่อความสะดวกในการพัฒนา
    app.run(debug=True)
