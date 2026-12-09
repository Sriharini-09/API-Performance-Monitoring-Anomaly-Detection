import numpy as np


def detect_anomaly(response_time, history):
    if len(history) < 2:
        return False, 0

    average = np.mean(history)
    standard_deviation = np.std(history)

    if standard_deviation == 0:
        return False, 0

    z_score = (response_time - average) / standard_deviation

    if abs(z_score) >= 2:
        return True, round(z_score, 2)

    return False, round(z_score, 2)