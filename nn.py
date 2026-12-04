import json
import os

import numpy as np


class NeuralNetwork:
    def __init__(self, input_size=7, hidden1=12, hidden2=12, output_size=1):
        self.input_size = input_size
        self.hidden1 = hidden1
        self.hidden2 = hidden2
        self.output_size = output_size
        # He initialization for tanh: sqrt(1 / fan_in)
        self.w1 = np.random.randn(input_size, hidden1) * np.sqrt(1.0 / input_size)
        self.b1 = np.zeros((1, hidden1))
        self.w2 = np.random.randn(hidden1, hidden2) * np.sqrt(1.0 / hidden1)
        self.b2 = np.zeros((1, hidden2))
        self.w3 = np.random.randn(hidden2, output_size) * np.sqrt(1.0 / hidden2)
        self.b3 = np.zeros((1, output_size))
        self.last_inputs = [0.0] * input_size
        self.last_h1 = np.zeros(hidden1)
        self.last_h2 = np.zeros(hidden2)
        self.last_output = [0.0]

    def forward(self, inputs):
        if len(inputs) != self.input_size:
            raise ValueError(f"expected {self.input_size} inputs, got {len(inputs)}")
        x = np.asarray(inputs, dtype=np.float64).reshape(1, -1)
        h1 = np.tanh(x @ self.w1 + self.b1)
        h2 = np.tanh(h1 @ self.w2 + self.b2)
        out = np.tanh(h2 @ self.w3 + self.b3)
        self.last_inputs = list(inputs)
        self.last_h1 = h1[0]
        self.last_h2 = h2[0]
        self.last_output = [float(out[0][0])]
        return self.last_output[0]

    def _expected_shapes(self):
        return {
            "w1": (self.input_size, self.hidden1),
            "b1": (1, self.hidden1),
            "w2": (self.hidden1, self.hidden2),
            "b2": (1, self.hidden2),
            "w3": (self.hidden2, self.output_size),
            "b3": (1, self.output_size),
        }

    def save_to_file(self, filename="best_brain.json", generation=1, extra=None):
        data = {
            "generation": int(generation),
            "input_size": self.input_size,
            "hidden1": self.hidden1,
            "hidden2": self.hidden2,
            "output_size": self.output_size,
            "w1": self.w1.tolist(),
            "b1": self.b1.tolist(),
            "w2": self.w2.tolist(),
            "b2": self.b2.tolist(),
            "w3": self.w3.tolist(),
            "b3": self.b3.tolist(),
        }
        if extra:
            data["meta"] = extra
        tmp = filename + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        os.replace(tmp, filename)
        return True

    def load_from_file(self, filename="best_brain.json"):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return None
        except (json.JSONDecodeError, OSError):
            return None

        required = ("w1", "b1", "w2", "b2", "w3", "b3")
        if not all(key in data for key in required):
            return None

        expected = self._expected_shapes()
        loaded = {}
        try:
            generation = int(data.get("generation", 1))
            if generation < 1:
                return None
            for key in required:
                arr = np.asarray(data[key], dtype=np.float64)
                if arr.shape != expected[key] or not np.all(np.isfinite(arr)):
                    return None
                loaded[key] = arr
        except (TypeError, ValueError, OverflowError):
            return None

        for key, arr in loaded.items():
            setattr(self, key, arr)
        return generation
