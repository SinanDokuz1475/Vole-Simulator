import glob
import os
import subprocess
import sys


def run_all_tests():
    test_files = sorted(glob.glob(os.path.join("tests", "*.txt")))
    if not test_files:
        print("tests/ klasorunde hic .txt test dosyasi bulunamadi.")
        sys.exit(1)

    passed = 0
    failed = 0

    for test_path in test_files:
        expected_path = test_path.replace(".txt", ".expected")
        if not os.path.exists(expected_path):
            print(f"[ATLANDI] {os.path.basename(test_path)} (.expected dosyasi yok)")
            continue

        cmd = [sys.executable, "vole.py", test_path]
        if "trace" in os.path.basename(test_path).lower():
            cmd.append("--trace")

        result = subprocess.run(cmd, capture_output=True, text=True)
        actual = result.stdout.strip().replace("\r\n", "\n")

        with open(expected_path, "r", encoding="utf-8") as f:
            expected = f.read().strip().replace("\r\n", "\n")

        if actual == expected:
            print(f"[BASARILI] {os.path.basename(test_path)}")
            passed += 1
        else:
            print(f"[BASARISIZ] {os.path.basename(test_path)}")
            print("--- Beklenen ---")
            print(expected)
            print("--- Gerceklesen ---")
            print(actual)
            print("------------------")
            failed += 1

    print(f"\nToplam: {passed + failed} | Basarili: {passed} | Basarisiz: {failed}")
    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    run_all_tests()