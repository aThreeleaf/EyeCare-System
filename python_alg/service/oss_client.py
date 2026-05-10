"""OSS Client for Python algorithm service.

Note: In the current architecture we prefer uploading through the Java backend.
This module is kept for compatibility and optional direct OSS upload from Python.
"""

import os
from pathlib import Path


def upload_file_to_oss(file_path: Path) -> str:
    """Optional direct upload.

    If Aliyun OSS env vars are not configured, this function raises.
    """
    if not isinstance(file_path, Path):
        file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(str(file_path))

    access_key_id = os.getenv("OSS_ACCESS_KEY_ID")
    access_key_secret = os.getenv("OSS_ACCESS_KEY_SECRET")
    endpoint = os.getenv("OSS_ENDPOINT")
    bucket_name = os.getenv("OSS_BUCKET_NAME")

    if not access_key_id or not access_key_secret or not endpoint or not bucket_name:
        raise RuntimeError("OSS env vars not configured (OSS_ACCESS_KEY_ID/OSS_ACCESS_KEY_SECRET/OSS_ENDPOINT/OSS_BUCKET_NAME)")

    try:
        import oss2
    except Exception as e:
        raise RuntimeError("oss2 is required for python oss upload. Please install aliyun-python-sdk-oss2") from e

    auth = oss2.Auth(access_key_id, access_key_secret)
    bucket = oss2.Bucket(auth, endpoint, bucket_name)

    object_name = f"python_alg/{file_path.name}"
    bucket.put_object_from_file(object_name, str(file_path))

    # Public URL (depends on bucket ACL / CDN settings)
    return f"https://{bucket_name}.{endpoint}/{object_name}"

