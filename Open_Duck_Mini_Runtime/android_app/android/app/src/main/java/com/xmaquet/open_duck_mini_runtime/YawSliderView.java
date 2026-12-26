package com.xmaquet.open_duck_mini_runtime;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.util.AttributeSet;
import android.view.MotionEvent;
import android.view.View;

/** Slider horizontal −1…1 (droite = positif). Relâche = 0. Translation latérale. */
public class YawSliderView extends View {
  private final Paint trackPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint tickPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint knobPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint ringPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private float nx;
  private float cx;
  private float cy;
  private float half;
  private float knobR;

  public YawSliderView(Context context) {
    super(context);
    init();
  }

  public YawSliderView(Context context, AttributeSet attrs) {
    super(context, attrs);
    init();
  }

  public YawSliderView(Context context, AttributeSet attrs, int defStyleAttr) {
    super(context, attrs, defStyleAttr);
    init();
  }

  private void init() {
    trackPaint.setColor(0xFF2A2A2A);
    trackPaint.setStyle(Paint.Style.FILL);
    tickPaint.setColor(0xFF8A8680);
    tickPaint.setStrokeWidth(3f);
    knobPaint.setColor(0xFF6A6864);
    knobPaint.setStyle(Paint.Style.FILL);
    ringPaint.setColor(0xFF8A8680);
    ringPaint.setStyle(Paint.Style.STROKE);
    ringPaint.setStrokeWidth(3.5f);
  }

  public float getNx() {
    return nx;
  }

  @Override
  protected void onSizeChanged(int w, int h, int oldw, int oldh) {
    super.onSizeChanged(w, h, oldw, oldh);
    cx = w / 2f;
    cy = h / 2f;
    knobR = Math.min(h / 2f - 4f, 22f);
    half = Math.max(1f, w / 2f - knobR - 8f);
  }

  @Override
  protected void onDraw(Canvas canvas) {
    super.onDraw(canvas);
    float trackH = Math.max(16f, knobR * 0.7f);
    canvas.drawRoundRect(cx - half, cy - trackH / 2f, cx + half, cy + trackH / 2f, 8f, 8f, trackPaint);
    canvas.drawLine(cx, cy - trackH, cx, cy + trackH, tickPaint);
    float kx = cx + nx * half;
    canvas.drawCircle(kx, cy, knobR, knobPaint);
    canvas.drawCircle(kx, cy, knobR, ringPaint);
  }

  @Override
  public boolean onTouchEvent(MotionEvent event) {
    switch (event.getActionMasked()) {
      case MotionEvent.ACTION_DOWN:
      case MotionEvent.ACTION_MOVE:
        nx = half > 0 ? (event.getX() - cx) / half : 0f;
        nx = Math.max(-1f, Math.min(1f, nx));
        invalidate();
        return true;
      case MotionEvent.ACTION_UP:
      case MotionEvent.ACTION_CANCEL:
        nx = 0f;
        invalidate();
        return true;
      default:
        return super.onTouchEvent(event);
    }
  }
}
