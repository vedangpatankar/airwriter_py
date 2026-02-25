import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['GLOG_minloglevel'] = '2'

from airwriter.main import main
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExited gracefully.")
