# ESP32 Physical Button Flight Simulator Controller Guide

## 🎮 Project Overview
Convert your mBlock flight simulator from touchscreen to physical buttons using ESP32 and 8 physical buttons.

---

## 📋 Hardware Components Needed

### Required Components:
1. **ESP32 Development Board** (1 unit)
2. **Push Buttons** (8 units) - Tactile push buttons
3. **Resistors** - 10kΩ (8 units) for pull-down resistors
4. **Jumper Wires** (Male-to-Male and Male-to-Female)
5. **Breadboard** (1 unit) - for prototyping
6. **USB Cable** - for ESP32 programming
7. **Android Tablet** (Redmi Pad) - already have
8. **Optional:** Button caps for better feel

---

## 🔌 ESP32 Pin Connections

### Button Mapping:
```
Button 1 (Bottom Left)    → GPIO 13
Button 2 (Bottom)         → GPIO 12
Button 3 (Bottom Center)  → GPIO 14
Button 4 (Bottom)         → GPIO 27
Button 5 (Bottom Right)   → GPIO 26
Button 6 (Back)           → GPIO 25
Button 7 (Continue)       → GPIO 33
Button 8 (Space)          → GPIO 32
```

### Wiring for Each Button:
```
[Button Pin 1] → [ESP32 GPIO Pin]
[Button Pin 2] → [10kΩ Resistor] → [GND]
[Button Pin 2] → Also connects to GND through resistor
```

**Detailed Wiring:**
1. Connect one side of each button to its designated GPIO pin
2. Connect the other side of each button to GND
3. Add a 10kΩ pull-down resistor between GPIO pin and GND
4. Connect ESP32 GND to breadboard ground rail

---

## 💻 ESP32 Code Setup

### Step 1: Install Arduino IDE
1. Download Arduino IDE from: https://www.arduino.cc/en/software
2. Install the software on your computer

### Step 2: Install ESP32 Board Support
1. Open Arduino IDE
2. Go to **File → Preferences**
3. In "Additional Board Manager URLs", add:
   ```
   https://dl.espressif.com/dl/package_esp32_index.json
   ```
4. Go to **Tools → Board → Boards Manager**
5. Search "ESP32" and install "esp32 by Espressif Systems"

### Step 3: Install Required Libraries
1. Go to **Sketch → Include Library → Manage Libraries**
2. Install: **BleKeyboard** library (for Bluetooth HID)
   - Search "BleKeyboard" by T-vK
   - Click Install

---

## 📝 ESP32 Code (Copy and Upload)

Save this as `ESP32_Flight_Controller.ino`:

```cpp
#include <BleKeyboard.h>

BleKeyboard bleKeyboard("FlightSim", "ESP32", 100);

const int BUTTON_PINS[9] = {13, 12, 14, 27, 26, 25, 33, 32, 35};
const char BUTTON_KEYS[9] = {'1', '2', '3', '4', '5', 'a', 'b', 'c', 'h'};

bool lastButtonState[9] = {false};
bool currentButtonState[9] = {false};
unsigned long lastDebounceTime[9] = {0};
const unsigned long debounceDelay = 50;
bool wasConnected = false;

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("Starting Flight Simulator Controller...");
  
  for (int i = 0; i < 9; i++) {
    pinMode(BUTTON_PINS[i], INPUT_PULLUP);
    lastButtonState[i] = HIGH;
  }
  
  bleKeyboard.begin();
  Serial.println("Waiting for Bluetooth connection...");
  Serial.println("Device name: FlightSim");
}

void loop() {
  // Check connection status
  if (bleKeyboard.isConnected() && !wasConnected) {
    Serial.println("*** BLUETOOTH CONNECTED! ***");
    wasConnected = true;
  } else if (!bleKeyboard.isConnected() && wasConnected) {
    Serial.println("Bluetooth disconnected. Waiting...");
    wasConnected = false;
  }
  
  for (int i = 0; i < 9; i++) {
    int reading = digitalRead(BUTTON_PINS[i]);
    
    if (reading != lastButtonState[i]) {
      lastDebounceTime[i] = millis();
    }
    
    if ((millis() - lastDebounceTime[i]) > debounceDelay) {
      if (reading != currentButtonState[i]) {
        currentButtonState[i] = reading;
        
        if (currentButtonState[i] == LOW) {
          Serial.print("Button ");
          Serial.print(i + 1);
          Serial.print(" pressed");
          
          if (bleKeyboard.isConnected()) {
            Serial.println(" -> Sent to tablet!");
            bleKeyboard.write(BUTTON_KEYS[i]);
          } else {
            Serial.println(" (not connected)");
          }
        }
      }
    }
    
    lastButtonState[i] = reading;
  }
  
  delay(10);
}
```

---

## 🔧 Uploading Code to ESP32

### Step-by-Step Upload Process:

1. **Connect ESP32 to Computer**
   - Use USB cable to connect ESP32 to your PC

2. **Select Board in Arduino IDE**
   - Go to **Tools → Board → ESP32 Arduino**
   - Select your ESP32 model (usually "ESP32 Dev Module")

3. **Select COM Port**
   - Go to **Tools → Port**
   - Select the COM port where ESP32 is connected
   - If you don't see it, install CP210x or CH340 USB drivers

4. **Configure Upload Settings**
   - Tools → Upload Speed → 115200
   - Tools → Flash Frequency → 80MHz
   - Tools → Partition Scheme → Default

5. **Upload Code**
   - Click **Upload** button (→ arrow icon)
   - Wait for "Done uploading" message
   - ESP32 will automatically restart

6. **Verify Upload**
   - Open **Tools → Serial Monitor**
   - Set baud rate to 115200
   - You should see "Starting Flight Simulator Controller..."

---

## 📱 Connecting ESP32 to Android Tablet

### Method 1: Bluetooth HID (Recommended - Using Code Above)

1. **Prepare ESP32:**
   - Upload the code above with BleKeyboard library
   - Power up ESP32 (via USB or battery)
   - Blue LED should blink (indicates BLE advertising)

2. **On Your Redmi Pad:**
   - Go to **Settings → Bluetooth**
   - Turn ON Bluetooth
   - Look for device named "**FlightSim**"
   - Tap to pair (no PIN required)
   - Once connected, it will show as "Keyboard"

3. **Test Connection:**
   - Open any text app on tablet
   - Press physical buttons
   - You should see characters appear

4. **Open mBlock App:**
   - Launch your flight simulator mBlock app
   - Physical buttons will now trigger the same actions as screen buttons!

### Method 2: USB OTG (Alternative)
- Use USB OTG cable to connect ESP32 to tablet
- Requires ESP32 to emulate USB HID device
- More complex, Bluetooth is easier

---

## 🔄 Modifying Your mBlock File

### Changes Needed in mBlock:

Since mBlock file is binary, you'll modify it in the mBlock IDE:

1. **Open mBlock App on Tablet**
   - Load your GIFS.mblock file

2. **Check Input Method:**
   - Verify if buttons use "When [button] clicked" blocks
   - OR "When [key] pressed" blocks

3. **If Using Touch Events - CHANGE TO:**
   ```
   Replace: "When sprite clicked" or touch events
   With: "When [key] pressed" events
   ```

4. **Key Mapping (Match ESP32 Code):**
   - Button 1 → When '1' key pressed
   - Button 2 → When '2' key pressed  
   - Button 3 → When '3' key pressed
   - Button 4 → When '4' key pressed
   - Button 5 → When '5' key pressed
   - Back Button → When 'b' key pressed
   - Continue Button → When 'c' key pressed
   - Space Button → When 'space' key pressed

5. **Remove/Hide Visual Buttons (Optional):**
   - Delete or hide the button sprites
   - OR keep them visible for visual feedback
   - Add transparency if you want them dimmed

6. **Test Each Button:**
   - Connect Bluetooth keyboard (ESP32)
   - Press each physical button
   - Verify correct action happens

### Specific mBlock Blocks to Use:
```
Events → "When [key] pressed"
```

---

## 🛠️ Wiring Diagram Description

```
                    ESP32
                 ___________
                |           |
    Button1 ----| GPIO 13   |
    Button2 ----| GPIO 12   |
    Button3 ----| GPIO 14   |
    Button4 ----| GPIO 27   |
    Button5 ----| GPIO 26   |
    Button6 ----| GPIO 25   |
    Button7 ----| GPIO 33   |
    Button8 ----| GPIO 32   |
                |           |
       GND -----| GND       |
                |___________|

Each button connects:
Button → GPIO Pin
Button → GND (with 10kΩ resistor)
```

**Physical Layout Suggestion:**
```
[Button 6]                    [Button 7]
   BACK                        CONTINUE

[Button 1] [Button 2] [Button 3] [Button 4] [Button 5]

            [Button 8 - SPACE]
```

---

## ✅ Testing Checklist

- [ ] All buttons wired correctly to ESP32
- [ ] ESP32 code uploaded successfully
- [ ] Serial Monitor shows button presses
- [ ] Bluetooth pairing successful
- [ ] Keys register in Android test app
- [ ] mBlock file modified to use key events
- [ ] All 8 buttons work in mBlock app
- [ ] Flight controls respond correctly

---

## 🐛 Troubleshooting

### ESP32 Won't Upload:
- Hold BOOT button while uploading
- Check correct COM port selected
- Install USB drivers (CP210x/CH340)

### Bluetooth Won't Connect:
- Restart ESP32
- Forget device on tablet and re-pair
- Check BleKeyboard library installed correctly

### Buttons Not Working:
- Check wiring with multimeter
- Verify GPIO pins in code match physical wiring
- Open Serial Monitor to see if ESP32 detects presses
- Use pull-up resistors (INPUT_PULLUP) as in code

### Wrong Keys Pressed:
- Modify BUTTON_KEYS array in ESP32 code
- Match with mBlock "When key pressed" events

---

## 🎯 Next Steps

1. **Gather all hardware components**
2. **Build circuit on breadboard** (test before soldering)
3. **Upload ESP32 code**
4. **Test button presses via Serial Monitor**
5. **Pair with Android tablet**
6. **Modify mBlock file** for keyboard input
7. **Test flight simulator** with physical buttons!
8. **Optional:** Build permanent enclosure

---

## 💡 Tips for Success

- **Start with 1-2 buttons** to test before wiring all 8
- **Use breadboard first** - don't solder immediately
- **Label each wire** to avoid confusion
- **Test buttons individually** with Serial Monitor
- **Keep ESP32 powered** during use (USB power bank works great)
- **Consider ergonomic button placement** for comfortable flight control

---

## 📚 Additional Resources

- ESP32 Pinout: https://randomnerdtutorials.com/esp32-pinout-reference-gpios/
- BleKeyboard Library: https://github.com/T-vK/ESP32-BLE-Keyboard
- Arduino ESP32 Guide: https://docs.espressif.com/projects/arduino-esp32/

---

**Good luck with your flight simulator build! 🚀✈️**
