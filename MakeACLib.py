import subprocess
import sys
import pathlib

from ACLibCommon import ParseArguments, PrepareACLib


def run_application(converterPath, srcPath, destPath):

    try:
        result = subprocess.run([
            str(converterPath),
            "hsf2l",
            str(srcPath),
            str(destPath)
        ])

        if result.returncode == 0:
            print("MakeLib Succeeded")
            return True
        else:
            print(f"MakeLib Failed: converter returned non-zero exit status {result.returncode}")
            return False

    except Exception as e:
        print("MakeLib Failed:", e)
        return False


def Main (argv):
    args = ParseArguments ('Convert ACLib library part sources (HSF) to gsm.')

    try:
        [_, target_folder_path, converterPath] = PrepareACLib (args)
    except Exception as e:
        print ("MakeLib Failed:", e)
        sys.exit (1)

    if converterPath is not None:
        try:
            src_folder_name = target_folder_path / 'Src'
            dest_folder_name = target_folder_path / 'Bin'
            srcPath = pathlib.Path (src_folder_name)
            destPath = pathlib.Path (dest_folder_name)

            ok = run_application(converterPath, srcPath, destPath)
            if not ok:
                sys.exit(1)

        except Exception as e:
            print (e)
            sys.exit (1)

    else:
        print ("Skip MakeLib: Not found ACLib folder")
        sys.exit()

if __name__ == "__main__":
    Main (sys.argv)
