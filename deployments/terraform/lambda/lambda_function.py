import boto3
import logging
import mimetypes
import os

logger = logging.getLogger()
logger.setLevel(logging.INFO)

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

            # ✅ Validar si ya está en /resized/
            if key.startswith("resized/"):
                logger.info(f"⏭️ Skipping already-resized file: {key}")
                continue

            # ✅ Validación defensiva del nombre
            if not key or key.endswith("/"):
                logger.info(f"⏭️ Skipping empty or folder-like key: {key}")
                continue

            # ✅ Detectar tipo MIME por extensión
            mime_type, _ = mimetypes.guess_type(key)
            if not mime_type or not mime_type.startswith("image/"):
                logger.info(f"⏭️ Skipping non-image file: {key} ({mime_type})")
                continue

            # ✅ Construir nuevo nombre en carpeta /resized/
            filename = os.path.basename(key)
            new_key = f"resized/{filename}"

            # ✅ Copiar imagen a carpeta /resized/
            s3.copy_object(
                Bucket=bucket,
                CopySource={'Bucket': bucket, 'Key': key},
                Key=new_key
            )
            logger.info(f"✅ Image copied to: {new_key}")

        except Exception as e:
            logger.exception(f"❌ Error processing {key}: {e}")
