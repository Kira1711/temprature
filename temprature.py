import time
import RPi.GPIO as GPIO

# Setup
GPIO.setmode(GPIO.BCM)
DHT_PIN = 4  # GPIO Pin (Pin 7 on Raspberry Pi)
MIN_TEMP = 20  # Minimum temperature in Celsius
MAX_TEMP = 30  # Maximum temperature in Celsius
MIN_HUMIDITY = 30  # Minimum humidity in percentage
MAX_HUMIDITY = 70  # Maximum humidity in percentage

# Read data from DHT22
def read_dht22(pin):
    MAX_TIMINGS = 85
    data = []
    
    # Send the start signal to the DHT22 sensor
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)
    time.sleep(0.02)  # 20ms low pulse
    GPIO.output(pin, GPIO.HIGH)
    time.sleep(0.00002)  # 20us high pulse
    
    # Change the pin to input to read data
    GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    
    # Wait for the sensor to respond (low pulse)
    while GPIO.input(pin) == GPIO.HIGH:
        pass
    
    # Sensor will send data in the form of a pulse
    count = 0
    for i in range(MAX_TIMINGS):
        count = 0
        while GPIO.input(pin) == GPIO.LOW:
            count += 1
            if count > 100:  # Timeout if the signal is too low
                break
        data.append(count)
    
    # Check if enough data has been received
    if len(data) < 40:
        print("❌ Error: Insufficient data received.")
        return None, None  # Invalid data

    # Parse the data to get the humidity and temperature
    humidity_bits = data[:16]
    temperature_bits = data[16:32]
    humidity = 0
    temperature = 0
    
    # Convert bits to actual values
    for i in range(8):
        humidity += (humidity_bits[i] << (7-i))
        temperature += (temperature_bits[i] << (7-i))
    
    # Return values in actual units
    humidity = humidity / 10.0
    temperature = temperature / 10.0
    
    return humidity, temperature

def check_sensor():
    humidity, temperature = read_dht22(DHT_PIN)
    
    if temperature is not None and humidity is not None:
        print(f"🌡 Temperature: {temperature:.2f}°C")
        print(f"💧 Humidity: {humidity:.2f}%")
        
        # Temperature Conditions
        if temperature < MIN_TEMP:
            print(f"⚠️ Warning: Temperature is too low! ({temperature:.2f}°C)")
        elif temperature > MAX_TEMP:
            print(f"⚠️ Warning: Temperature is too high! ({temperature:.2f}°C)")
        else:
            print(f"✅ Temperature is within the normal range. ({temperature:.2f}°C)")

        # Humidity Conditions
        if humidity < MIN_HUMIDITY:
            print(f"⚠️ Warning: Humidity is too low! ({humidity:.2f}%)")
        elif humidity > MAX_HUMIDITY:
            print(f"⚠️ Warning: Humidity is too high! ({humidity:.2f}%)")
        else:
            print(f"✅ Humidity is within the normal range. ({humidity:.2f}%)")

        print("-" * 40)  # Separator for readability
    else:
        print('❌ Failed to read sensor data.')

if __name__ == "__main__":
    try:
        while True:
            check_sensor()
            time.sleep(5)  # Delay between each reading (in seconds)
    except KeyboardInterrupt:
        print("🔴 Program stopped.")
        GPIO.cleanup()  # Clean up GPIO settings
