
import serial
import argparse
import struct
from datetime import datetime
import time
import os

TEMP_1_IDX = 2
TEMP_2_IDX = 3
TEMP_3_IDX = 4
TEMP_4_IDX = 5

REQUEST_TEMP = "\xaa\x55\x01\x03\x03"
TEMP_FORMAT_STR = '<HHHHHHb'


def less_boring_sleep(seconds):
    for i in range(seconds):
        if (i % 5) == 0:
            print(i,end='',flush=True)
        else:
            print('.',end='',flush=True)
        time.sleep(1)
    print("\n",flush=True)

def main():
    parser = argparse.ArgumentParser(
                    prog='Temperature Logger',
                    description='Logs temperatures from this shitty reader',
                    epilog='Bret Tech 2025')
    parser.add_argument('-s','--serialport')
    parser.add_argument('-o','--output')
    parser.add_argument('-f','--frequency', help="Seconds between samples", default=10)
    parser.add_argument('-d','--duration', help="Duration in mn", default=10)

    args = parser.parse_args()

    total_s = int(args.duration) * 60
    delay = int(args.frequency)
    samples = total_s / delay
    

    print(args.serialport)

    # read 13
    ser = serial.Serial(
        port=args.serialport,  # Example: '/dev/ttyS0' or 'COM3'
        baudrate=9600,
        timeout=1  # Timeout in seconds for read operations
        )
    
    with open(args.output, 'a') as fileout:
        i = 0
        while i < samples:
            i += 1
            try:
                ser.write(REQUEST_TEMP.encode())
                now = datetime.now()
                formatted_timestamp = now.strftime("%Y-%m-%d-%H:%M:%S")

                datain = ser.read(13)
                datain = struct.unpack(TEMP_FORMAT_STR, datain)

                strout = f"{formatted_timestamp}, "\
                        f"{int(time.time())}, "\
                        f"{datain[TEMP_1_IDX]/10.0}, "\
                        f"{datain[TEMP_2_IDX]/10.0}, "\
                        f"{datain[TEMP_3_IDX]/10.0}, "\
                        f"{datain[TEMP_4_IDX]/10.0}\n"

            
                print(datain, end='')
                print(strout, end='-')
                fileout.write(strout)
                fileout.flush()
                os.fsync(fileout.fileno())
            except:
                print("Better luck next time")
                break
            less_boring_sleep(delay)

    ser.close()
    


#  55 AA 01 0B E6 00 E6 00 EB 00 E4 00 A6            Uª..æ.æ.ë.ä.¦
 







if __name__ == "__main__":
    while True:
        main()