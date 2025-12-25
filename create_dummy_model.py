from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense
import os

# Ensure model folder exists
os.makedirs("model", exist_ok=True)

# Dummy CNN model
model = Sequential([
    Conv2D(16, (3,3), activation='relu', input_shape=(224,224,3)),
    MaxPooling2D(2,2),

    Conv2D(32, (3,3), activation='relu'),
    MaxPooling2D(2,2),

    Flatten(),
    Dense(64, activation='relu'),
    Dense(3, activation='sigmoid')  # N, P, K (0–1 range)
])

model.compile(optimizer="adam", loss="mse")

# 🔥 IMPORTANT FIX — save inside model folder
model.save("model/leaf_model.h5")

print("Dummy model created successfully ✔✔✔")