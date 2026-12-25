package com.bssmacro

import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.graphics.Path
import android.os.Handler
import android.os.Looper
import android.view.accessibility.AccessibilityEvent

class MacroAccessibilityService : AccessibilityService() {
    companion object { @Volatile var instance: MacroAccessibilityService? = null }
    private val handler = Handler(Looper.getMainLooper())
    @Volatile private var running = false
    private var step = 0

    override fun onServiceConnected() { instance = this }
    override fun onAccessibilityEvent(event: AccessibilityEvent?) {}
    override fun onInterrupt() { stopMacro() }
    override fun onDestroy() { stopMacro(); instance = null; super.onDestroy() }

    fun startMacro() {
        if (running) return
        running = true
        step = 0
        handler.post(::nextMove)
    }

    fun stopMacro() {
        running = false
        handler.removeCallbacksAndMessages(null)
    }

    private fun nextMove() {
        if (!running) return
        val prefs = getSharedPreferences("macro", MODE_PRIVATE)
        val pattern = prefs.getInt("pattern", 0)
        val duration = (prefs.getFloat("duration", 2f) * 1000).toLong()
        val jump = prefs.getBoolean("jump", false)
        val metrics = resources.displayMetrics
        val w = metrics.widthPixels.toFloat()
        val h = metrics.heightPixels.toFloat()
        val x = w * 0.15f
        val y = h * 0.78f
        val dx = w * 0.10f
        val dy = h * 0.12f
        val direction = when (pattern) {
            1 -> if (step % 2 == 0) Pair(-dx, -dy) else Pair(dx, -dy)
            2 -> if (step % 2 == 0) Pair(-dx, 0f) else Pair(dx, 0f)
            else -> Pair(0f, -dy)
        }
        val path = Path().apply {
            moveTo(x, y)
            lineTo((x + direction.first).coerceIn(1f, w - 1), (y + direction.second).coerceIn(1f, h - 1))
        }
        val stroke = GestureDescription.StrokeDescription(path, 0, duration.coerceIn(500, 8000))
        val gesture = GestureDescription.Builder().addStroke(stroke).build()
        dispatchGesture(gesture, object : GestureResultCallback() {
            override fun onCompleted(gestureDescription: GestureDescription?) {
                if (!running) return
                if (jump) tap(w * 0.88f, h * 0.72f)
                step++
                handler.postDelayed(::nextMove, 250)
            }
            override fun onCancelled(gestureDescription: GestureDescription?) {
                if (running) handler.postDelayed(::nextMove, 500)
            }
        }, handler)
    }

    private fun tap(x: Float, y: Float) {
        val path = Path().apply { moveTo(x, y) }
        val gesture = GestureDescription.Builder()
            .addStroke(GestureDescription.StrokeDescription(path, 0, 60)).build()
        dispatchGesture(gesture, null, handler)
    }
}
