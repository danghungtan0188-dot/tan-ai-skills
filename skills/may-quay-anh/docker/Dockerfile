# Moi truong tach lop do sau cho skill may-quay-anh (chay trong Docker de Smart App Control khong chan DLL tren Windows).
# Build: docker build -t att-depth:1 skills/may-quay-anh/docker
FROM python:3.11-slim
RUN pip install --no-cache-dir "onnxruntime==1.19.2" "opencv-python-headless==4.10.0.84" "numpy==1.26.4" "pillow==10.4.0" "huggingface_hub==0.25.2"
ENV PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2
WORKDIR /skill
