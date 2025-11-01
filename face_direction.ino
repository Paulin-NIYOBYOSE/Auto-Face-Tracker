// === Pin definitions ===
#define IN1 8
#define IN2 9
#define IN3 10
#define IN4 11

// === Stepper configuration (28BYJ-48 with ULN2003 driver) ===
const int stepPattern[8][4] = {
  {1, 0, 0, 0}, {1, 1, 0, 0},
  {0, 1, 0, 0}, {0, 1, 1, 0},
  {0, 0, 1, 0}, {0, 0, 1, 1},
  {0, 0, 0, 1}, {1, 0, 0, 1}
};

const int STEPS_PER_REV = 4096;         // ~4096 for full rotation
const float DEG_PER_STEP = 360.0 / STEPS_PER_REV;
int current_steps = (int)(90 / DEG_PER_STEP);  // start centered (~90°)

void setup() {
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  Serial.begin(9600);
  Serial.println("✅ Stepper ready to track face");
}

// Run one step in current direction
void stepMotor(int stepIndex) {
  int patternIndex = stepIndex % 8;
  if (patternIndex < 0) patternIndex += 8;
  digitalWrite(IN1, stepPattern[patternIndex][0]);
  digitalWrite(IN2, stepPattern[patternIndex][1]);
  digitalWrite(IN3, stepPattern[patternIndex][2]);
  digitalWrite(IN4, stepPattern[patternIndex][3]);
  delayMicroseconds(2000); // adjust speed
}

// Move stepper to a specific angle (with limits)
void moveToAngle(int target_angle) {
  if (target_angle < 30 || target_angle > 150) return;

  int target_steps = (int)(target_angle / DEG_PER_STEP);
  int steps_to_move = target_steps - current_steps;
  int direction = (steps_to_move > 0) ? 1 : -1;
  steps_to_move = abs(steps_to_move);

  for (int i = 0; i < steps_to_move; i++) {
    current_steps += direction;
    stepMotor(current_steps);
  }

  Serial.print("Moved to ");
  Serial.print(target_angle);
  Serial.println("°");
}

void loop() {
  if (Serial.available()) {
    String data = Serial.readStringUntil('\n');
    data.trim();
    int angle = data.toInt();
    if (angle > 0) {
      moveToAngle(angle);
    }
  }
}
