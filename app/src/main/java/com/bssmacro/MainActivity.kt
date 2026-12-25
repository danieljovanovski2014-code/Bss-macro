package com.bssmacro

import android.app.Activity
import android.content.Intent
import android.os.Bundle
import android.provider.Settings
import android.view.Gravity
import android.widget.*

class MainActivity : Activity() {
    private lateinit var status: TextView
    private lateinit var pattern: Spinner
    private lateinit var seconds: EditText
    private lateinit var jump: CheckBox

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(28, 36, 28, 24)
        }
        root.addView(TextView(this).apply { text = "BSS MACRO"; textSize = 28f })
        root.addView(TextView(this).apply {
            text = "Android touch-control prototype. Open Roblox manually and enter the field first."
            textSize = 15f
        })
        pattern = Spinner(this).also {
            it.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item,
                listOf("Forward sweep", "Zigzag sweep", "Left-right sweep"))
        }
        root.addView(label("Movement pattern"))
        root.addView(pattern)
        seconds = EditText(this).apply {
            hint = "Seconds per movement (default 2)"
            setText("2")
            inputType = 2
        }
        root.addView(label("Movement duration"))
        root.addView(seconds)
        jump = CheckBox(this).apply { text = "Tap jump between movements" }
        root.addView(jump)
        root.addView(button("Enable Android accessibility control") {
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
        })
        root.addView(button("START") {
            val duration = seconds.text.toString().toFloatOrNull()?.coerceIn(0.5f, 8f) ?: 2f
            getSharedPreferences("macro", MODE_PRIVATE).edit()
                .putInt("pattern", pattern.selectedItemPosition)
                .putFloat("duration", duration)
                .putBoolean("jump", jump.isChecked).apply()
            if (MacroAccessibilityService.instance == null) {
                status.text = "Enable BSS Macro controls in Android Accessibility settings, then return."
            } else {
                MacroAccessibilityService.instance?.startMacro()
                status.text = "Running. Switch to Roblox. Stop here anytime."
            }
        })
        root.addView(button("STOP") {
            MacroAccessibilityService.instance?.stopMacro()
            status.text = "Stopped"
        })
        status = TextView(this).apply { text = "Ready"; textSize = 16f }
        root.addView(status)
        root.addView(TextView(this).apply {
            text = "Limitations: this version uses timed joystick gestures. It does not yet read pollen/backpack state or automatically navigate to the hive. Android games may reject accessibility gestures on some devices."
            textSize = 13f
        })
        setContentView(ScrollView(this).apply { addView(root) })
    }

    private fun label(value: String) = TextView(this).apply { text = value; textSize = 16f; setPadding(0, 18, 0, 4) }
    private fun button(value: String, action: () -> Unit) = Button(this).apply {
        text = value
        setOnClickListener { action() }
    }
}
