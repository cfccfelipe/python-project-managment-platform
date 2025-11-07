import boto3
import logging
import os
from PIL import Image
from io import BytesIO

logger = logging.getLogger()
logger.setLevel(logging.INFO)

MAX_WIDTH = 500  # 🔧 Umbral de redimensionamiento

def lambda_handler(event, context):
    s3 = boto3.client('s3')

    if 'Records' not in event:
        logger.warning("⚠️ No S3 records found in event.")
        return

    for record in event['Records']:
        try:
            bucket = record['s3']['bucket']['name']
            key = record['s3']['object']['key']
            logger.info(f"📦 Processing file: {key} in bucket: {bucket}")

            # ✅ Descargar el archivo a memoria
            obj = s3.get_object(Bucket=bucket, Key=key)
            content_type = obj['ContentType']
            body = obj['Body'].read()

            # ✅ Filtrar solo imágenes
            if not content_type.startswith("image/"):
                logger.info(f"⏭️ Skipping non-image file: {key} ({content_type})")
                continue

            # ✅ Abrir imagen con Pillow
            image = Image.open(BytesIO(body))
            width, height = image.size
            logger.info(f"🖼️ Original size: {width}x{height}")

            # ✅ Redimensionar si excede el umbral
            if width > MAX_WIDTH:
                ratio = MAX_WIDTH / float(width)
                new_size = (MAX_WIDTH, int(height * ratio))
                image = image.resize(new_size, Image.ANTIALIAS)
                logger.info(f"📐 Resized to: {new_size[0]}x{new_size[1]}")
            else:
                logger.info("📏 Image within threshold, saving original.")

            # ✅ Guardar imagen (original o redimensionada) en /tmp
            tmp_path = f"/tmp/resized_{os.path.basename(key)}"
            image.save(tmp_path)

            # ✅ Subir imagen a carpeta /resized/
            resized_key = f"resized/{os.path.basename(key)}"
            s3.upload_file(tmp_path, bucket, resized_key)
            logger.info(f"✅ Image uploaded to: {resized_key}")

        except Exception as e:
            logger.exception(f"❌ Error processing {key}: {e}")
