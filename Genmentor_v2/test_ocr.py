import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 60)
print("Testing OCR library installation")
print("=" * 60)

try:
    import easyocr
    print("[OK] EasyOCR is installed")
    OCR_AVAILABLE = True
except ImportError as e:
    print(f"[ERROR] EasyOCR not installed: {e}")
    OCR_AVAILABLE = False
    sys.exit(1)

try:
    from PIL import Image
    print("[OK] Pillow is installed")
except ImportError as e:
    print(f"[ERROR] Pillow not installed: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("OCR_AVAILABLE =", OCR_AVAILABLE)
print("All dependencies OK!")
print("=" * 60)
