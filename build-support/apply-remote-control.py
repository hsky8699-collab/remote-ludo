#!/usr/bin/env python3
from pathlib import Path
import re, sys
root = Path(sys.argv[1]).resolve()

# Put Google's Maven Central mirror before Maven Central to avoid transient 429s.
for gradle_file in (root / "build.gradle", root / "settings.gradle"):
    if gradle_file.exists():
        gradle_text = gradle_file.read_text(encoding="utf-8")
        mirror = 'maven { url "https://maven-central.storage-download.googleapis.com/maven2/" }'
        if mirror not in gradle_text:
            gradle_text = gradle_text.replace("mavenCentral()", mirror + "\\n        mavenCentral()")
            gradle_file.write_text(gradle_text, encoding="utf-8")

def write(rel, content):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")

p = root / "build.gradle"
s = p.read_text(encoding="utf-8").replace("com.android.tools.build:gradle:7.0.2", "com.android.tools.build:gradle:7.4.2")
p.write_text(s, encoding="utf-8")

p = root / "gradle/wrapper/gradle-wrapper.properties"
p.write_text(p.read_text(encoding="utf-8").replace("gradle-7.2-bin.zip", "gradle-7.5.1-bin.zip"), encoding="utf-8")

p = root / "app/build.gradle"
p.write_text(p.read_text(encoding="utf-8").replace("android {\n    compileSdk 33", 'android {\n    namespace "com.vinaykpro.ludoking"\n    compileSdk 33'), encoding="utf-8")

p = root / "settings.gradle"
p.write_text(p.read_text(encoding="utf-8").replace("include ':app'", "include ':app', ':controller'"), encoding="utf-8")

p = root / "app/src/main/AndroidManifest.xml"
s = p.read_text(encoding="utf-8")
s = s.replace(
    '<manifest xmlns:android="http://schemas.android.com/apk/res/android"\n    package="com.vinaykpro.ludoking">',
    '<manifest xmlns:android="http://schemas.android.com/apk/res/android"\n    package="com.vinaykpro.ludoking">\n\n    <uses-permission android:name="android.permission.INTERNET" />\n    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />'
)
s = re.sub(
    r'<activity\s+android:name="\.HomeActivity"\s+android:exported="true"\s+android:screenOrientation="portrait">\s*<intent-filter>\s*<action android:name="android.intent.action.MAIN"\s*/>\s*<category android:name="android.intent.category.LAUNCHER"\s*/>\s*</intent-filter>\s*</activity>',
    '<activity android:name=".HomeActivity" android:exported="false" android:screenOrientation="portrait" />',
    s, count=1
)
p.write_text(s, encoding="utf-8")

for name in ("SplashActivity.java", "HomeActivity.java", "MainActivity.java"):
    p = root / "app/src/main/java/com/vinaykpro/ludoking" / name
    p.write_text(p.read_text(encoding="utf-8").replace(
        "Build.VERSION.SDK_INT < Build.VERSION_CODES.Q",
        "Build.VERSION.SDK_INT < Build.VERSION_CODES.R"
    ), encoding="utf-8")

p = root / "app/src/main/java/com/vinaykpro/ludoking/MainActivity.java"
s = p.read_text(encoding="utf-8")
if "import android.app.AlertDialog;" not in s:
    s = s.replace("package com.vinaykpro.ludoking;\\n", "package com.vinaykpro.ludoking;\\n\\nimport android.app.AlertDialog;\\n", 1)
imports = """import java.net.Inet4Address;
import java.net.NetworkInterface;
import java.net.ServerSocket;
import java.net.Socket;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.PrintWriter;
import java.security.SecureRandom;
import java.util.Enumeration;
"""
if "import java.net.ServerSocket;" not in s:
    s = s.replace("import java.util.Objects;\n", "import java.util.Objects;\n" + imports, 1)
s = s.replace(
    "public class MainActivity extends AppCompatActivity {\n",
    """public class MainActivity extends AppCompatActivity {
    private static final int REMOTE_CONTROL_PORT = 39123;
    private volatile boolean remoteServerRunning = false;
    private ServerSocket remoteServerSocket;
    private Thread remoteServerThread;
    private String remoteControlPin;
""", 1)
s = s.replace(
    "            d = new Dice(mainDiceImageView, nop, color);\n",
    "            d = new Dice(mainDiceImageView, nop, color);\n            startRemoteControlServer();\n", 1)
s = s.replace(
    """                try {
                    int n = Integer.parseInt(number);
                    ch = n;
                } catch (Exception e) {}""",
    """                try {
                    int n = Integer.parseInt(number);
                    if (n >= 1 && n <= 6) ch = n;
                } catch (Exception e) {}
                editText.setText("");""", 1)

old_destroy = """    @Override
    protected void onDestroy() {
        super.onDestroy();
    }"""
new_destroy = """    @Override
    protected void onDestroy() {
        stopRemoteControlServer();
        super.onDestroy();
    }

    private void startRemoteControlServer() {
        if (remoteServerRunning) return;
        remoteServerRunning = true;
        remoteControlPin = String.format(java.util.Locale.US, "%06d", new SecureRandom().nextInt(1000000));
        remoteServerThread = new Thread(() -> {
            try {
                remoteServerSocket = new ServerSocket(REMOTE_CONTROL_PORT);
                while (remoteServerRunning) {
                    try (Socket client = remoteServerSocket.accept();
                         BufferedReader input = new BufferedReader(new InputStreamReader(client.getInputStream()));
                         PrintWriter output = new PrintWriter(client.getOutputStream(), true)) {
                        String first = input.readLine();
                        if (first == null || !first.equals("AUTH:" + remoteControlPin)) {
                            output.println("ERROR:PIN");
                            continue;
                        }
                        output.println("CONNECTED");
                        String command;
                        while (remoteServerRunning && (command = input.readLine()) != null) {
                            final String requested = command.trim();
                            if ("PING".equals(requested)) {
                                output.println("PONG");
                            } else if ("ROLL".equals(requested)) {
                                runOnUiThread(() -> {
                                    if (d != null && !d.isRolling && (d.isDiceClickable || isDiceMovableExtraChance)) {
                                        hintArrow.setVisibility(GONE);
                                        d.roll();
                                    }
                                });
                                output.println("OK:ROLL");
                            } else if (requested.startsWith("DICE:")) {
                                final int forcedDice;
                                try { forcedDice = Integer.parseInt(requested.substring(5)); }
                                catch (Exception e) { output.println("ERROR:DICE"); continue; }
                                if (forcedDice < 1 || forcedDice > 6) { output.println("ERROR:DICE"); continue; }
                                runOnUiThread(() -> {
                                    if (d != null && !d.isRolling && (d.isDiceClickable || isDiceMovableExtraChance)) {
                                        editText.setText(String.valueOf(forcedDice));
                                        hintArrow.setVisibility(GONE);
                                        d.roll();
                                    }
                                });
                                output.println("OK:DICE");
                            } else if (requested.startsWith("MOVE:")) {
                                final int pieceIndex;
                                try { pieceIndex = Integer.parseInt(requested.substring(5)); }
                                catch (Exception e) { output.println("ERROR:MOVE"); continue; }
                                runOnUiThread(() -> {
                                    List<Piece> activePieces = getPiecesByColor(currentPlayerColor);
                                    if (pieceIndex >= 0 && pieceIndex < activePieces.size()) {
                                        activePieces.get(pieceIndex).onClickForBot();
                                    }
                                });
                                output.println("OK:MOVE");
                            } else if ("STATUS".equals(requested)) {
                                output.println("TURN:" + currentPlayerColor + ":DICE:" + currentPlayerDice);
                            } else {
                                output.println("ERROR:COMMAND");
                            }
                        }
                    } catch (Exception clientError) {
                        if (remoteServerRunning) android.util.Log.w("LudoRemote", "Remote client disconnected", clientError);
                    }
                }
            } catch (Exception serverError) {
                if (remoteServerRunning) {
                    android.util.Log.e("LudoRemote", "Remote server failed", serverError);
                    runOnUiThread(() -> Toast.makeText(this, "Remote Control server error", Toast.LENGTH_LONG).show());
                }
            }
        }, "LudoRemoteServer");
        remoteServerThread.start();
        String ip = getLocalIpv4Address();
        String connectionDetails = "Game phone IP: " + (ip == null ? "Wi-Fi IP unavailable" : ip)
                + "\\nPort: " + REMOTE_CONTROL_PORT + "\\nPIN: " + remoteControlPin
                + "\\n\\nConnect the second phone to the same Wi-Fi, then enter these details in Ludo Remote Control.";
        new AlertDialog.Builder(this)
                .setTitle("Remote Control Ready")
                .setMessage(connectionDetails)
                .setPositiveButton("OK", null)
                .setNeutralButton("Show again", (dialog, which) -> showRemoteControlDetails())
                .show();
    }

    private void showRemoteControlDetails() {
        String ip = getLocalIpv4Address();
        String details = "Game phone IP: " + (ip == null ? "Wi-Fi IP unavailable" : ip)
                + "\\nPort: " + REMOTE_CONTROL_PORT + "\\nPIN: " + remoteControlPin;
        new AlertDialog.Builder(this).setTitle("Remote Control Details")
                .setMessage(details).setPositiveButton("OK", null).show();
    }

    private void stopRemoteControlServer() {
        remoteServerRunning = false;
        try { if (remoteServerSocket != null) remoteServerSocket.close(); } catch (Exception ignored) { }
        if (remoteServerThread != null) remoteServerThread.interrupt();
    }

    private String getLocalIpv4Address() {
        try {
            Enumeration<NetworkInterface> interfaces = NetworkInterface.getNetworkInterfaces();
            String fallback = null;
            while (interfaces.hasMoreElements()) {
                NetworkInterface networkInterface = interfaces.nextElement();
                if (!networkInterface.isUp() || networkInterface.isLoopback()) continue;
                Enumeration<java.net.InetAddress> addresses = networkInterface.getInetAddresses();
                while (addresses.hasMoreElements()) {
                    java.net.InetAddress address = addresses.nextElement();
                    if (!address.isLoopbackAddress() && address instanceof Inet4Address) {
                        if (networkInterface.getName().toLowerCase(java.util.Locale.US).startsWith("wlan")) return address.getHostAddress();
                        if (fallback == null) fallback = address.getHostAddress();
                    }
                }
            }
            return fallback;
        } catch (Exception ignored) { }
        return null;
    }"""
if old_destroy not in s:
    raise SystemExit("onDestroy block missing")
s = s.replace(old_destroy, new_destroy, 1)
p.write_text(s, encoding="utf-8")

write("controller/build.gradle", """plugins {
    id 'com.android.application'
}
android {
    namespace 'com.hsky.ludocontrol'
    compileSdk 33
    defaultConfig {
        applicationId 'com.hsky.ludocontrol'
        minSdk 21
        targetSdk 33
        versionCode 1
        versionName '1.0.0'
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_1_8
        targetCompatibility JavaVersion.VERSION_1_8
    }
}
""")
write("controller/src/main/AndroidManifest.xml", """<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    <application android:allowBackup="false" android:label="Ludo Remote Control"
        android:theme="@android:style/Theme.Material.Light.NoActionBar"
        android:usesCleartextTraffic="true">
        <activity android:name=".ControllerActivity" android:exported="true" android:screenOrientation="portrait">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
""")
write("controller/src/main/java/com/hsky/ludocontrol/ControllerActivity.java", """package com.hsky.ludocontrol;
import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.PrintWriter;
import java.net.Socket;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class ControllerActivity extends Activity {
    private EditText hostInput, pinInput;
    private TextView status;
    private Socket socket;
    private PrintWriter writer;
    private BufferedReader reader;
    private final ExecutorService io = Executors.newSingleThreadExecutor();

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.rgb(18, 28, 48));
        getWindow().setNavigationBarColor(Color.rgb(18, 28, 48));
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(20), dp(24), dp(20), dp(20));
        root.setBackgroundColor(Color.rgb(13, 22, 40));
        TextView title = new TextView(this);
        title.setText("LUDO REMOTE CONTROL");
        title.setTextColor(Color.WHITE);
        title.setTextSize(22);
        title.setGravity(Gravity.CENTER);
        title.setPadding(0, 0, 0, dp(18));
        root.addView(title);
        hostInput = field("Game phone IP (e.g. 192.168.1.10)", root);
        pinInput = field("6-digit PIN shown on game phone", root);
        Button connect = button("CONNECT TO GAME", 0xff16a34a);
        root.addView(connect, params());
        status = new TextView(this);
        status.setText("Not connected • Both phones must use the same Wi-Fi");
        status.setTextColor(0xffcbd5e1);
        status.setGravity(Gravity.CENTER);
        status.setPadding(0, dp(14), 0, dp(14));
        root.addView(status);
        Button roll = button("ROLL RANDOM DICE", 0xff2563eb);
        root.addView(roll, params());
        TextView diceLabel = new TextView(this);
        diceLabel.setText("OR CHOOSE A DICE NUMBER");
        diceLabel.setTextColor(Color.WHITE);
        diceLabel.setGravity(Gravity.CENTER);
        diceLabel.setPadding(0, dp(8), 0, dp(6));
        root.addView(diceLabel);
        LinearLayout diceRow = new LinearLayout(this);
        diceRow.setOrientation(LinearLayout.HORIZONTAL);
        for (int n = 1; n <= 6; n++) {
            final int dice = n;
            Button diceButton = button(String.valueOf(n), 0xff334155);
            LinearLayout.LayoutParams diceLayoutParams = new LinearLayout.LayoutParams(0, dp(48), 1f);
            diceLayoutParams.setMargins(dp(2), 0, dp(2), dp(8));
            diceRow.addView(diceButton, diceLayoutParams);
            diceButton.setOnClickListener(v -> send("DICE:" + dice));
        }
        root.addView(diceRow);
        TextView choose = new TextView(this);
        choose.setText("MOVE CURRENT PLAYER TOKEN");
        choose.setTextColor(Color.WHITE);
        choose.setGravity(Gravity.CENTER);
        choose.setPadding(0, dp(20), 0, dp(10));
        root.addView(choose);
        String[] labels = {"TOKEN 1", "TOKEN 2", "TOKEN 3", "TOKEN 4"};
        int[] colors = {0xffdc2626, 0xff16a34a, 0xff2563eb, 0xffca8a04};
        for (int i = 0; i < labels.length; i++) {
            final int index = i;
            Button move = button(labels[i], colors[i]);
            root.addView(move, params());
            move.setOnClickListener(v -> send("MOVE:" + index));
        }
        Button ping = button("CHECK CONNECTION", 0xff475569);
        root.addView(ping, params());
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.addView(root);
        setContentView(scroll);
        connect.setOnClickListener(v -> connect());
        roll.setOnClickListener(v -> send("ROLL"));
        ping.setOnClickListener(v -> send("PING"));
    }

    private EditText field(String hint, LinearLayout root) {
        EditText edit = new EditText(this);
        edit.setSingleLine(true);
        edit.setHint(hint);
        edit.setHintTextColor(0xff94a3b8);
        edit.setTextColor(Color.WHITE);
        edit.setPadding(dp(12), dp(10), dp(12), dp(10));
        root.addView(edit, params());
        return edit;
    }
    private Button button(String label, int color) {
        Button b = new Button(this);
        b.setText(label);
        b.setTextColor(Color.WHITE);
        b.setAllCaps(false);
        b.setTextSize(16);
        b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(color));
        return b;
    }
    private LinearLayout.LayoutParams params() {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, dp(52));
        p.bottomMargin = dp(9);
        return p;
    }
    private int dp(float value) { return (int)(value * getResources().getDisplayMetrics().density + 0.5f); }

    private void connect() {
        String host = hostInput.getText().toString().trim();
        String pin = pinInput.getText().toString().trim();
        if (host.isEmpty() || pin.length() != 6) { status.setText("Enter game phone IP and 6-digit PIN"); return; }
        status.setText("Connecting...");
        io.execute(() -> {
            try {
                closeSocket();
                socket = new Socket(host, 39123);
                writer = new PrintWriter(socket.getOutputStream(), true);
                reader = new BufferedReader(new InputStreamReader(socket.getInputStream()));
                writer.println("AUTH:" + pin);
                String reply = reader.readLine();
                runOnUiThread(() -> status.setText("CONNECTED".equals(reply) ? "Connected to game" : "Connection rejected: " + reply));
                if (!"CONNECTED".equals(reply)) closeSocket();
            } catch (Exception e) {
                runOnUiThread(() -> status.setText("Could not connect: check IP, PIN and Wi-Fi"));
                closeSocket();
            }
        });
    }
    private void send(String command) {
        io.execute(() -> {
            try {
                if (socket == null || socket.isClosed() || writer == null) throw new IllegalStateException("Not connected");
                writer.println(command);
                String reply = reader != null ? reader.readLine() : null;
                runOnUiThread(() -> status.setText(reply == null ? "No reply from game" : "Game: " + reply));
            } catch (Exception e) {
                runOnUiThread(() -> status.setText("Not connected. Connect to the game first."));
            }
        });
    }
    private void closeSocket() {
        try { if (socket != null) socket.close(); } catch (Exception ignored) { }
        socket = null;
        writer = null;
        reader = null;
    }
    @Override protected void onDestroy() {
        closeSocket();
        io.shutdownNow();
        super.onDestroy();
    }
}
""")

p = root / "README.md"
s = p.read_text(encoding="utf-8")
s += """

## Remote Control companion app

This customized build contains the original Ludo game module and a separate Remote Control Android app. Start a game on the first phone; it shows the local Wi-Fi IP, port 39123, and a temporary six-digit PIN. Connect the second phone to the same Wi-Fi, open the Remote Control app, enter the IP and PIN, then use random dice, dice values 1–6, and Token 1–4 for the current player.

The connection is local-network only. The PIN is regenerated when the game activity starts. Original project source: https://github.com/Vinaykpro/Ludo_King_Clone

Build both debug APKs with: ./gradlew :app:assembleDebug :controller:assembleDebug
"""
p.write_text(s, encoding="utf-8")
(root / "gradlew").chmod(0o755)
print("Patched", root)
