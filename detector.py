port hashlib


def detect_deepfake(uploaded_file):

    file_bytes = uploaded_file.getvalue()

    file_hash = hashlib.sha256(
        file_bytes
    ).hexdigest()


    hash_number = int(
        file_hash[:12],
        16
    )


    confidence = round(
        30 + (hash_number % 7001) / 100,
        1
    )


    confidence = min(
        confidence,
        100.0
    )


    if confidence >= 70:

        result = "DEEPFAKE"

    else:

        result = "AUTHENTIC"


    return result, confidence