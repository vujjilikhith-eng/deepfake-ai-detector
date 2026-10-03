import hashlib


def generate_fingerprint(file_bytes):

    return hashlib.sha256(
        file_bytes
    ).hexdigest()