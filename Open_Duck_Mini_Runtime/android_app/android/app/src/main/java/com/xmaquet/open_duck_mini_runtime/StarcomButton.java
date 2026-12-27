package com.xmaquet.open_duck_mini_runtime;

import android.content.Context;
import android.content.res.TypedArray;
import android.graphics.Canvas;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.PorterDuff;
import android.graphics.PorterDuffColorFilter;
import android.graphics.RectF;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.util.AttributeSet;
import android.view.View;
import androidx.core.content.ContextCompat;
import androidx.core.content.res.ResourcesCompat;
import java.util.Locale;

/**
 * Bouton console vaisseau aligné sur le visuel de référence :
 * cadre graphite chanfreiné, liseré lumineux segmenté, inserts centraux, icône + libellé.
 */
public class StarcomButton extends View {
  private static final int DEFAULT_ACCENT = 0xFF3DFFF3;

  private final Paint framePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint frameOuterPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint frameInnerPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint innerPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint glowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint glowSoftPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint insertPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint insertEdgePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint markPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint separatorPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint labelPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Path framePath = new Path();
  private final Path innerPath = new Path();
  private final Path insertPath = new Path();
  private final RectF frameRect = new RectF();
  private final RectF innerRect = new RectF();

  private String label = "";
  private Drawable icon;
  private int accent = DEFAULT_ACCENT;
  private boolean compact;

  public StarcomButton(Context context) {
    super(context);
    init(null);
  }

  public StarcomButton(Context context, AttributeSet attrs) {
    super(context, attrs);
    init(attrs);
  }

  public StarcomButton(Context context, AttributeSet attrs, int defStyleAttr) {
    super(context, attrs, defStyleAttr);
    init(attrs);
  }

  private void init(AttributeSet attrs) {
    setClickable(true);
    setFocusable(true);
    setWillNotDraw(false);
    setLayerType(LAYER_TYPE_SOFTWARE, null);

    framePaint.setStyle(Paint.Style.FILL);
    frameOuterPaint.setStyle(Paint.Style.STROKE);
    frameOuterPaint.setStrokeWidth(dp(1.6f));
    frameOuterPaint.setColor(0xFF1A1E22);
    frameInnerPaint.setStyle(Paint.Style.STROKE);
    frameInnerPaint.setStrokeWidth(dp(1.2f));
    frameInnerPaint.setColor(0xFF8B939A);

    innerPaint.setStyle(Paint.Style.FILL);

    glowPaint.setStyle(Paint.Style.STROKE);
    glowPaint.setStrokeCap(Paint.Cap.BUTT);
    glowSoftPaint.setStyle(Paint.Style.STROKE);
    glowSoftPaint.setStrokeCap(Paint.Cap.BUTT);

    insertPaint.setStyle(Paint.Style.FILL);
    insertEdgePaint.setStyle(Paint.Style.STROKE);
    insertEdgePaint.setStrokeWidth(dp(1.1f));
    insertEdgePaint.setColor(0xFF9AA3AA);

    markPaint.setStyle(Paint.Style.STROKE);
    markPaint.setStrokeWidth(dp(1.8f));
    markPaint.setStrokeCap(Paint.Cap.ROUND);
    markPaint.setColor(0xFFFF9A2A);

    separatorPaint.setStyle(Paint.Style.STROKE);
    separatorPaint.setStrokeWidth(dp(1.3f));

    labelPaint.setColor(0xFFF7F9FA);
    labelPaint.setTextAlign(Paint.Align.CENTER);
    labelPaint.setLetterSpacing(0.12f);
    Typeface face = ResourcesCompat.getFont(getContext(), R.font.rajdhani_semibold);
    if (face != null) {
      labelPaint.setTypeface(face);
    } else {
      labelPaint.setTypeface(Typeface.create("sans-serif-condensed", Typeface.BOLD));
    }

    if (attrs != null) {
      TypedArray a = getContext().obtainStyledAttributes(attrs, R.styleable.StarcomButton);
      String xmlLabel = a.getString(R.styleable.StarcomButton_starcomLabel);
      if (xmlLabel != null) {
        label = xmlLabel;
      }
      int iconId = a.getResourceId(R.styleable.StarcomButton_starcomIcon, 0);
      if (iconId != 0) {
        icon = ContextCompat.getDrawable(getContext(), iconId);
      }
      accent = a.getColor(R.styleable.StarcomButton_starcomAccent, DEFAULT_ACCENT);
      compact = a.getBoolean(R.styleable.StarcomButton_starcomCompact, false);
      a.recycle();
    }
    applyAccent();
    setContentDescription(label);
  }

  public void setLabel(String next) {
    label = next == null ? "" : next;
    setContentDescription(label);
    requestLayout();
    invalidate();
  }

  public void setIcon(Drawable next) {
    icon = next;
    invalidate();
  }

  public void setAccent(int color) {
    accent = color;
    applyAccent();
    invalidate();
  }

  private void applyAccent() {
    glowPaint.setColor(accent);
    glowSoftPaint.setColor(accent);
    separatorPaint.setColor(accent);
    if (icon != null) {
      icon = icon.mutate();
      icon.setColorFilter(new PorterDuffColorFilter(accent, PorterDuff.Mode.SRC_IN));
    }
  }

  private float dp(float value) {
    return value * getResources().getDisplayMetrics().density;
  }

  @Override
  protected void onMeasure(int widthMeasureSpec, int heightMeasureSpec) {
    int widthMode = MeasureSpec.getMode(widthMeasureSpec);
    int widthSize = MeasureSpec.getSize(widthMeasureSpec);
    int heightMode = MeasureSpec.getMode(heightMeasureSpec);
    int heightSize = MeasureSpec.getSize(heightMeasureSpec);
    int preferredH = Math.round(dp(compact ? 46 : 80));
    int height = heightMode == MeasureSpec.EXACTLY ? heightSize : preferredH;
    if (heightMode == MeasureSpec.AT_MOST) {
      height = Math.min(preferredH, heightSize);
    }

    int width;
    if (widthMode == MeasureSpec.EXACTLY) {
      width = widthSize;
    } else {
      labelPaint.setTextSize(Math.min(dp(compact ? 15 : 24), height * (compact ? 0.38f : 0.36f)));
      float textW = labelPaint.measureText(label.toUpperCase(Locale.FRENCH));
      int preferredW = Math.round(textW + dp(compact ? 28 : 120));
      preferredW = Math.max(preferredW, Math.round(dp(compact ? 64 : 160)));
      width = widthMode == MeasureSpec.AT_MOST ? Math.min(preferredW, widthSize) : preferredW;
    }
    setMeasuredDimension(width, height);
  }

  @Override
  protected void drawableStateChanged() {
    super.drawableStateChanged();
    invalidate();
  }

  @Override
  protected void onDraw(Canvas canvas) {
    super.onDraw(canvas);
    float w = getWidth();
    float h = getHeight();
    if (w <= 4f || h <= 4f) {
      return;
    }

    boolean pressed = isPressed();
    boolean tight = compact || w < dp(118) || h < dp(58);
    float chamfer = Math.min(dp(tight ? 10 : 18), h * 0.28f);
    float inset = dp(tight ? 1.6f : 2.2f);
    frameRect.set(inset, inset, w - inset, h - inset);
    buildChamfer(framePath, frameRect, chamfer);

    framePaint.setShader(
        new LinearGradient(
            0,
            0,
            0,
            h,
            pressed ? 0xFF5C646C : 0xFF4C545C,
            pressed ? 0xFF262B30 : 0xFF2A3035,
            Shader.TileMode.CLAMP));
    canvas.drawPath(framePath, framePaint);
    canvas.drawPath(framePath, frameOuterPaint);

    float innerInset = dp(tight ? 4.4f : 7.2f);
    innerRect.set(
        frameRect.left + innerInset,
        frameRect.top + innerInset,
        frameRect.right - innerInset,
        frameRect.bottom - innerInset);
    float innerChamfer = Math.max(dp(tight ? 5 : 9), chamfer - innerInset * 0.72f);
    buildChamfer(innerPath, innerRect, innerChamfer);
    innerPaint.setShader(
        new LinearGradient(
            0,
            innerRect.top,
            0,
            innerRect.bottom,
            pressed ? 0xFF123033 : 0xFF0C1C1E,
            pressed ? 0xFF0A1618 : 0xFF081012,
            Shader.TileMode.CLAMP));
    canvas.drawPath(innerPath, innerPaint);
    canvas.drawPath(innerPath, frameInnerPaint);

    boolean showInserts = !tight && w >= dp(140);
    drawGlowSegments(canvas, innerRect, innerChamfer, pressed, showInserts);
    if (showInserts) {
      drawInsert(canvas, w * 0.5f, frameRect.top, true);
      drawInsert(canvas, w * 0.5f, frameRect.bottom, false);
    }

    String shown = label.toUpperCase(Locale.FRENCH);
    float textCenterX;
    if (!tight && icon != null) {
      float iconBox = Math.min(dp(32), h * 0.42f);
      float iconLeft = innerRect.left + dp(18);
      float iconTop = (h - iconBox) * 0.5f;
      icon.setBounds(
          Math.round(iconLeft),
          Math.round(iconTop),
          Math.round(iconLeft + iconBox),
          Math.round(iconTop + iconBox));
      icon.draw(canvas);
      float sepX = iconLeft + iconBox + dp(14);
      canvas.drawLine(sepX, innerRect.top + dp(12), sepX, innerRect.bottom - dp(12), separatorPaint);
      textCenterX = (sepX + innerRect.right) * 0.5f;
      labelPaint.setTextSize(Math.min(dp(24), h * 0.36f));
    } else {
      textCenterX = w * 0.5f;
      labelPaint.setTextSize(Math.min(dp(tight ? 15 : 24), h * (tight ? 0.38f : 0.36f)));
    }
    float textY = h * 0.5f - (labelPaint.descent() + labelPaint.ascent()) * 0.5f;
    canvas.drawText(shown, textCenterX, textY, labelPaint);
  }

  private void drawGlowSegments(
      Canvas canvas, RectF r, float chamfer, boolean pressed, boolean showInserts) {
    float insertGap = showInserts ? dp(34) : 0f;
    float cornerGap = dp(tightGap());
    float glowWidth = pressed ? dp(3.6f) : dp(2.4f);
    glowPaint.setStrokeWidth(glowWidth);
    glowPaint.setShadowLayer(pressed ? dp(11) : dp(7), 0, 0, accent);
    glowSoftPaint.setStrokeWidth(pressed ? dp(8) : dp(5.5f));
    glowSoftPaint.setAlpha(pressed ? 80 : 46);
    glowSoftPaint.setShadowLayer(pressed ? dp(8) : dp(5), 0, 0, accent);

    float cx = r.centerX();
    if (showInserts) {
      glowLine(canvas, r.left + chamfer + cornerGap, r.top, cx - insertGap, r.top);
      glowLine(canvas, cx + insertGap, r.top, r.right - chamfer - cornerGap, r.top);
      glowLine(canvas, r.left + chamfer + cornerGap, r.bottom, cx - insertGap, r.bottom);
      glowLine(canvas, cx + insertGap, r.bottom, r.right - chamfer - cornerGap, r.bottom);
    } else {
      glowLine(canvas, r.left + chamfer + cornerGap, r.top, r.right - chamfer - cornerGap, r.top);
      glowLine(
          canvas, r.left + chamfer + cornerGap, r.bottom, r.right - chamfer - cornerGap, r.bottom);
    }
    // Côtés.
    glowLine(canvas, r.left, r.top + chamfer + cornerGap, r.left, r.bottom - chamfer - cornerGap);
    glowLine(canvas, r.right, r.top + chamfer + cornerGap, r.right, r.bottom - chamfer - cornerGap);
    // Chanfreins 45°.
    glowLine(
        canvas,
        r.left + cornerGap,
        r.top + chamfer - cornerGap,
        r.left + chamfer - cornerGap,
        r.top + cornerGap);
    glowLine(
        canvas,
        r.right - chamfer + cornerGap,
        r.top + cornerGap,
        r.right - cornerGap,
        r.top + chamfer - cornerGap);
    glowLine(
        canvas,
        r.left + cornerGap,
        r.bottom - chamfer + cornerGap,
        r.left + chamfer - cornerGap,
        r.bottom - cornerGap);
    glowLine(
        canvas,
        r.right - chamfer + cornerGap,
        r.bottom - cornerGap,
        r.right - cornerGap,
        r.bottom - chamfer + cornerGap);
  }

  private float tightGap() {
    return compact ? 2.2f : 3.5f;
  }

  private void glowLine(Canvas canvas, float x0, float y0, float x1, float y1) {
    canvas.drawLine(x0, y0, x1, y1, glowSoftPaint);
    canvas.drawLine(x0, y0, x1, y1, glowPaint);
  }

  private void drawInsert(Canvas canvas, float cx, float edgeY, boolean top) {
    float outer = dp(46);
    float inner = dp(34);
    float depth = dp(11);
    insertPath.reset();
    if (top) {
      insertPath.moveTo(cx - outer, edgeY);
      insertPath.lineTo(cx + outer, edgeY);
      insertPath.lineTo(cx + inner, edgeY + depth);
      insertPath.lineTo(cx - inner, edgeY + depth);
    } else {
      insertPath.moveTo(cx - outer, edgeY);
      insertPath.lineTo(cx + outer, edgeY);
      insertPath.lineTo(cx + inner, edgeY - depth);
      insertPath.lineTo(cx - inner, edgeY - depth);
    }
    insertPath.close();
    insertPaint.setShader(
        new LinearGradient(
            cx,
            top ? edgeY : edgeY - depth,
            cx,
            top ? edgeY + depth : edgeY,
            0xFF6E767E,
            0xFF2C3237,
            Shader.TileMode.CLAMP));
    canvas.drawPath(insertPath, insertPaint);
    canvas.drawPath(insertPath, insertEdgePaint);

    float markY0 = top ? edgeY + dp(2.4f) : edgeY - dp(8.2f);
    float markY1 = top ? edgeY + dp(8.2f) : edgeY - dp(2.4f);
    float gap = dp(6.2f);
    for (int i = -1; i <= 1; i++) {
      float mx = cx + i * gap;
      canvas.drawLine(mx - dp(1.6f), markY1, mx + dp(1.6f), markY0, markPaint);
    }
  }

  private static void buildChamfer(Path path, RectF r, float c) {
    path.reset();
    path.moveTo(r.left + c, r.top);
    path.lineTo(r.right - c, r.top);
    path.lineTo(r.right, r.top + c);
    path.lineTo(r.right, r.bottom - c);
    path.lineTo(r.right - c, r.bottom);
    path.lineTo(r.left + c, r.bottom);
    path.lineTo(r.left, r.bottom - c);
    path.lineTo(r.left, r.top + c);
    path.close();
  }
}
