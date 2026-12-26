import numpy as np
import os
import pickle

from queue import Empty, Full, Queue
from threading import Thread
import time


def imu_calib_path():
    """Fichier machine, comme duck_config.json : ~/imu_calib_data.pkl."""
    env = os.environ.get("BDX_IMU_CALIB", "").strip()
    if env:
        return os.path.expanduser(env)
    return os.path.join(os.path.expanduser("~"), "imu_calib_data.pkl")


def finite_vec3(raw):
    """Return a finite length-3 float array, or None if the sample is unusable.

    BNO055 I2C often yields (None, None, None) before NDOF is ready. np.array of
    that is dtype=object; indexing then subtracting an offset raises TypeError
    and used to kill the IMU worker.
    """
    if raw is None:
        return None
    try:
        vals = [float(v) for v in raw]
    except (TypeError, ValueError):
        return None
    if len(vals) != 3:
        return None
    arr = np.asarray(vals, dtype=float)
    if not np.isfinite(arr).all():
        return None
    return arr


# TODO filter spikes
class Imu:
    def __init__(
        self,
        sampling_freq,
        user_pitch_bias=0,
        calibrate=False,
        upside_down=True,
        guided=False,
    ):
        import adafruit_bno055
        import board
        import busio

        self.sampling_freq = sampling_freq
        self.calibrate = calibrate

        i2c = busio.I2C(board.SCL, board.SDA)
        self.imu = adafruit_bno055.BNO055_I2C(i2c)

        # self.imu.mode = adafruit_bno055.IMUPLUS_MODE
        # self.imu.mode = adafruit_bno055.ACCGYRO_MODE
        # self.imu.mode = adafruit_bno055.GYRONLY_MODE
        self.imu.mode = adafruit_bno055.NDOF_MODE
        # self.imu.mode = adafruit_bno055.NDOF_FMC_OFF_MODE

        if upside_down:
            self.imu.axis_remap = (
                adafruit_bno055.AXIS_REMAP_Y,
                adafruit_bno055.AXIS_REMAP_X,
                adafruit_bno055.AXIS_REMAP_Z,
                adafruit_bno055.AXIS_REMAP_NEGATIVE,
                adafruit_bno055.AXIS_REMAP_NEGATIVE,
                adafruit_bno055.AXIS_REMAP_NEGATIVE,
            )

        else:
            self.imu.axis_remap = (
                adafruit_bno055.AXIS_REMAP_Y,
                adafruit_bno055.AXIS_REMAP_X,
                adafruit_bno055.AXIS_REMAP_Z,
                adafruit_bno055.AXIS_REMAP_NEGATIVE,
                adafruit_bno055.AXIS_REMAP_POSITIVE,
                adafruit_bno055.AXIS_REMAP_POSITIVE,
            )

        if self.calibrate:
            self.imu.mode = adafruit_bno055.NDOF_MODE
            if guided:
                return
            calibrated = self.imu.calibrated
            while not calibrated:
                print("Calibration status: ", self.imu.calibration_status)
                print("Calibrated : ", self.imu.calibrated)
                calibrated = self.imu.calibrated
                time.sleep(0.1)
            print("CALIBRATION DONE")
            self.write_offsets()
            exit()

        path = imu_calib_path()
        if os.path.exists(path):
            imu_calib_data = pickle.load(open(path, "rb"))
            self.imu.mode = adafruit_bno055.CONFIG_MODE
            time.sleep(0.1)
            self.imu.offsets_accelerometer = imu_calib_data["offsets_accelerometer"]
            self.imu.offsets_gyroscope = imu_calib_data["offsets_gyroscope"]
            self.imu.offsets_magnetometer = imu_calib_data["offsets_magnetometer"]
            self.imu.mode = adafruit_bno055.NDOF_MODE
            time.sleep(0.1)
            print("IMU calib loaded", path)
        else:
            print("imu_calib_data.pkl not found")
            print("Imu is running uncalibrated")

        self.x_offset = 0

        # self.tare_x()

        self.last_imu_data = [0, 0, 0, 0]
        self.last_imu_data = {
            "gyro": [0, 0, 0],
            "accelero": [0, 0, 0],
        }
        self.imu_queue = Queue(maxsize=1)
        Thread(target=self.imu_worker, daemon=True).start()

    def calib_status(self):
        st = self.imu.calibration_status
        if st is None or len(st) != 4:
            return (0, 0, 0, 0)
        return tuple(int(x) if x is not None else 0 for x in st)

    def write_offsets(self):
        imu_calib_data = {
            "offsets_accelerometer": self.imu.offsets_accelerometer,
            "offsets_gyroscope": self.imu.offsets_gyroscope,
            "offsets_magnetometer": self.imu.offsets_magnetometer,
        }
        for k, v in imu_calib_data.items():
            print(k, v, flush=True)
        path = imu_calib_path()
        pickle.dump(imu_calib_data, open(path, "wb"))
        print("Saved", path, flush=True)
        return path

    def tare_x(self):
        print("Taring x ...")
        x_values = []
        num_values = 100
        ok = False
        while not ok:
            sample = finite_vec3(self.imu.acceleration)
            if sample is None:
                time.sleep(0.01)
                continue
            x_values.append(sample[0])

            x_values = x_values[-num_values:]

            if len(x_values) == num_values:
                mean = np.mean(x_values)
                std = np.std(x_values)
                if std < 0.05:
                    ok = True
                    self.x_offset = mean
                    print("Tare x done")
                else:
                    print(std)

            time.sleep(0.01)

    def imu_worker(self):
        while True:
            s = time.time()
            try:
                gyro = finite_vec3(self.imu.gyro)
                accelero = finite_vec3(self.imu.acceleration)
                if gyro is None or accelero is None:
                    time.sleep(max(0, 1 / self.sampling_freq))
                    continue

                accelero = accelero.copy()
                accelero[0] -= self.x_offset

                data = {
                    "gyro": gyro,
                    "accelero": accelero,
                }

                if self.imu_queue.full():
                    try:
                        self.imu_queue.get_nowait()
                    except Empty:
                        pass
                try:
                    self.imu_queue.put_nowait(data)
                except Full:
                    pass
            except Exception as e:
                print("[IMU]:", e)

            took = time.time() - s
            time.sleep(max(0, 1 / self.sampling_freq - took))

    def get_data(self):
        try:
            self.last_imu_data = self.imu_queue.get(False)  # non blocking
        except Exception:
            pass

        return self.last_imu_data


if __name__ == "__main__":
    imu = Imu(50, upside_down=False)
    while True:
        data = imu.get_data()
        # print(data)
        print("gyro", np.around(data["gyro"], 3))
        print("accelero", np.around(data["accelero"], 3))
        print("---")
        time.sleep(1 / 25)
