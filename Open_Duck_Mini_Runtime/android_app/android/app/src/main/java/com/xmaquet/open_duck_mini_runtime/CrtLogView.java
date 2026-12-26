package com.xmaquet.open_duck_mini_runtime;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.util.AttributeSet;
import android.view.MotionEvent;
import android.view.View;
import java.util.ArrayList;
import java.util.List;

/**
 * Console phosphor style Computer Space : texte commandes / ack, scanlines, coins vectoriels.
 */
public class CrtLogView extends View {
  private static final int TITLE_PX = 13;
  private static final int BODY_PX = 12;

  private final Paint bgPaint = new Paint();
  private final Paint borderPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint innerPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint tickPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint scanPaint = new Paint();
  private final Paint titlePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint textPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint cursorPaint = new Paint();
  private final Paint cleanFill = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint cleanLabel = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final RectF cleanRect = new RectF();
  private final List<String> lines = new ArrayList<>();
  private boolean cleanPressed;
  private OnCleanListener onClean;
  private final Runnable blink =
      new Runnable() {
        @Override
        public void run() {
          invalidate();
          postDelayed(this, 400);
        }
      };

  public CrtLogView(Context context) {
    super(context);
    init();
  }

  public CrtLogView(Context context, AttributeSet attrs) {
    super(context, attrs);
    init();
  }

  public CrtLogView(Context context, AttributeSet attrs, int defStyleAttr) {
    super(context, attrs, defStyleAttr);
    init();
  }

  private void init() {
    setWillNotDraw(false);
    bgPaint.setColor(0xFF030B0C);
    bgPaint.setStyle(Paint.Style.FILL);

    borderPaint.setColor(0xFF5CFFF7);
    borderPaint.setStyle(Paint.Style.STROKE);
    borderPaint.setStrokeWidth(2.5f);

    innerPaint.setColor(0xFF1A5C58);
    innerPaint.setStyle(Paint.Style.STROKE);
    innerPaint.setStrokeWidth(1f);

    tickPaint.setColor(0xFF5CFFF7);
    tickPaint.setStrokeWidth(2.5f);
    tickPaint.setStyle(Paint.Style.STROKE);

    scanPaint.setColor(0x2200FFFF);
    scanPaint.setStrokeWidth(1f);

    titlePaint.setColor(0xFF5CFFF7);
    titlePaint.setTextSize(sp(TITLE_PX));
    titlePaint.setTypeface(Typeface.create(Typeface.MONOSPACE, Typeface.BOLD));
    titlePaint.setLetterSpacing(0.12f);
    titlePaint.setShadowLayer(8f, 0, 0, 0x885CFFF7);

    textPaint.setColor(0xFFB8FFF8);
    textPaint.setTextSize(sp(BODY_PX));
    textPaint.setTypeface(Typeface.MONOSPACE);
    textPaint.setShadowLayer(6f, 0, 0, 0x665CFFF7);

    cursorPaint.setColor(0xCC5CFFF7);

    cleanFill.setStyle(Paint.Style.FILL);
    cleanLabel.setColor(0xFF5CFFF7);
    cleanLabel.setTextSize(sp(11));
    cleanLabel.setTypeface(Typeface.create(Typeface.MONOSPACE, Typeface.BOLD));
    cleanLabel.setTextAlign(Paint.Align.CENTER);
    setClickable(true);
  }

  public void setOnCleanListener(OnCleanListener listener) {
    onClean = listener;
  }

  public interface OnCleanListener {
    void onClean();
  }

  private float sp(int sp) {
    return sp * getResources().getDisplayMetrics().scaledDensity;
  }

  private float dp(int dp) {
    return dp * getResources().getDisplayMetrics().density;
  }

  @Override
  public boolean onTouchEvent(MotionEvent event) {
    float x = event.getX();
    float y = event.getY();
    float slop = dp(8);
    boolean inClean =
        x >= cleanRect.left - slop
            && x <= cleanRect.right + slop
            && y >= cleanRect.top - slop
            && y <= cleanRect.bottom + slop;
    int action = event.getActionMasked();
    if (action == MotionEvent.ACTION_DOWN && inClean) {
      cleanPressed = true;
      invalidate();
      return true;
    }
    if (action == MotionEvent.ACTION_MOVE && cleanPressed) {
      if (!inClean) {
        cleanPressed = false;
        invalidate();
      }
      return true;
    }
    if (action == MotionEvent.ACTION_UP && cleanPressed) {
      cleanPressed = false;
      invalidate();
      if (inClean && onClean != null) {
        onClean.onClean();
      }
      return true;
    }
    if (action == MotionEvent.ACTION_CANCEL && cleanPressed) {
      cleanPressed = false;
      invalidate();
      return true;
    }
    return super.onTouchEvent(event);
  }

  public void setLines(List<String> next) {
    lines.clear();
    if (next != null) {
      lines.addAll(next);
    }
    invalidate();
  }

  @Override
  protected void onDraw(Canvas canvas) {
    super.onDraw(canvas);
    float w = getWidth();
    float h = getHeight();
    if (w <= 0 || h <= 0) {
      return;
    }

    canvas.drawRect(0, 0, w, h, bgPaint);

    float inset = 3f;
    canvas.drawRect(inset, inset, w - inset, h - inset, borderPaint);
    canvas.drawRect(inset + 4f, inset + 4f, w - inset - 4f, h - inset - 4f, innerPaint);

    float tick = 14f;
    float x0 = inset;
    float y0 = inset;
    float x1 = w - inset;
    float y1 = h - inset;
    canvas.drawLine(x0, y0, x0 + tick, y0, tickPaint);
    canvas.drawLine(x0, y0, x0, y0 + tick, tickPaint);
    canvas.drawLine(x1, y0, x1 - tick, y0, tickPaint);
    canvas.drawLine(x1, y0, x1, y0 + tick, tickPaint);
    canvas.drawLine(x0, y1, x0 + tick, y1, tickPaint);
    canvas.drawLine(x0, y1, x0, y1 - tick, tickPaint);
    canvas.drawLine(x1, y1, x1 - tick, y1, tickPaint);
    canvas.drawLine(x1, y1, x1, y1 - tick, tickPaint);

    float pad = 12f;
    float titleY = pad + titlePaint.getTextSize();
    canvas.drawText("COMPUTER LOGS", pad, titleY, titlePaint);

    float btnH = dp(26);
    float btnW = dp(64);
    float btnTop = pad - 2f;
    cleanRect.set(w - pad - btnW, btnTop, w - pad, btnTop + btnH);
    cleanFill.setColor(cleanPressed ? 0x665CFFF7 : 0x225CFFF7);
    canvas.drawRoundRect(cleanRect, 3f, 3f, cleanFill);
    canvas.drawRoundRect(cleanRect, 3f, 3f, borderPaint);
    canvas.drawText(
        "Clean",
        cleanRect.centerX(),
        cleanRect.centerY() + cleanLabel.getTextSize() * 0.35f,
        cleanLabel);

    float ruleY = Math.max(titleY, cleanRect.bottom) + 6f;
    canvas.drawLine(pad, ruleY, w - pad, ruleY, innerPaint);

    float lineH = textPaint.getTextSize() * 1.28f;
    float bodyTop = ruleY + 8f;
    float bodyBottom = h - pad;
    int fit = Math.max(1, (int) ((bodyBottom - bodyTop) / lineH));
    int start = Math.max(0, lines.size() - fit);
    float y = bodyTop + textPaint.getTextSize();
    for (int i = start; i < lines.size(); i++) {
      canvas.drawText(lines.get(i), pad, y, textPaint);
      y += lineH;
    }

    if ((System.currentTimeMillis() / 400) % 2 == 0) {
      float cx = pad;
      float cy = Math.min(y - lineH + 2f, bodyBottom - 4f);
      canvas.drawRect(cx, cy - textPaint.getTextSize() + 2f, cx + 8f, cy + 2f, cursorPaint);
    }

    for (float sy = inset + 1; sy < h - inset; sy += 3f) {
      canvas.drawLine(inset, sy, w - inset, sy, scanPaint);
    }

  }

  @Override
  protected void onAttachedToWindow() {
    super.onAttachedToWindow();
    removeCallbacks(blink);
    post(blink);
  }

  @Override
  protected void onDetachedFromWindow() {
    removeCallbacks(blink);
    super.onDetachedFromWindow();
  }
}
