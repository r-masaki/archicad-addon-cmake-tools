import subprocess
import sys
import pathlib

from ACLibCommon import ParseArguments, PrepareACLib


def run_application(converterPath, srcPath, destPath):

    try:
        result = subprocess.call([
            str(converterPath),
            "l2hsf",
            str(srcPath),
            str(destPath)
        ])

        if result == 0:
            print("RevertLib Succeeded")
            return True
        else:
            print(f"RevertLib Failed: converter returned non-zero exit status {result}")
            return False

    except Exception as e:
        print("RevertLib Failed:", e)
        return False


def Main (argv):
    args = ParseArguments ('Convert ACLib library parts (gsm) back to HSF sources.')

    try:
        [_, target_folder_path, converterPath] = PrepareACLib (args)
    except Exception as e:
        print ("RevertLib Failed:", e)
        sys.exit (1)

    if converterPath is not None:
        try:
            src_folder_name = target_folder_path / 'Bin'
            dest_folder_name = target_folder_path /'Rev'

            srcPath = pathlib.Path (src_folder_name)
            destPath = pathlib.Path (dest_folder_name)

            if not run_application(converterPath, srcPath, destPath):
                sys.exit (1)

        except Exception as e:
                print (e)
                sys.exit (1)

    else:
        print ("Error RevertLib: Not found ACLib folder")
        sys.exit()

if __name__ == "__main__":
    Main (sys.argv)
