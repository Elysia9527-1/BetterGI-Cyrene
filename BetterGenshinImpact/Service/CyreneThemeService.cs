using System;
using System.Windows;
using System.Windows.Media;
using Wpf.Ui.Appearance;

namespace BetterGenshinImpact.Service;

/// <summary>
/// 昔涟配色运行时注入（Cyrene Theme）。
///
/// 为什么不能只靠 XAML：WPF-UI 的 ApplicationThemeManager.Apply() 会重建
/// ThemesDictionary 与 ControlsDictionary，合并字典里的同名键会被 Fluent 原值冲掉；
/// 而且控件模板大量使用 StaticResource，读取发生在模板实例化时，
/// 合并顺序稍有不慎就拿不到覆盖值。
///
/// 因此这里在主题应用之后，直接把画刷与颜色写进 Application.Current.Resources，
/// 让后续创建的控件（尤其是切换主题、切换窗口之后新建的页面）稳定地读到昔涟色板。
/// </summary>
public static class CyreneThemeService
{
    // 昔涟色板：夜空紫底 + 粉色强调 + 薰衣草辅助
    private static Color Accent = Color.FromRgb(0xF5, 0xA8, 0xC9);
    private static Color AccentDeep = Color.FromRgb(0xE0, 0x71, 0x9B);
    private static Color Lavender = Color.FromRgb(0xB7, 0x9C, 0xFF);
    private static Color NightBase = Color.FromRgb(0x15, 0x10, 0x1D);

    private static bool _hooked;

    /// <summary>
    /// 按皮肤预设切换强调色，再整体重刷一遍主题。必须在 UI 线程调用。
    /// </summary>
    public static void ApplyPreset(string? skin)
    {
        if (Application.Current is not { } app)
        {
            return;
        }

        if (!app.Dispatcher.CheckAccess())
        {
            app.Dispatcher.Invoke(() => ApplyPreset(skin));
            return;
        }

        switch (skin)
        {
            case "starry":
                // 星夜：蓝紫唱主角，粉色只留点点
                Accent = Color.FromRgb(0x9F, 0xB6, 0xFF);
                AccentDeep = Color.FromRgb(0x6E, 0x8B, 0xE8);
                Lavender = Color.FromRgb(0xE3, 0xA8, 0xF0);
                NightBase = Color.FromRgb(0x0F, 0x13, 0x24);
                break;
            case "sakura":
                // 樱花绯：更浓一点的粉
                Accent = Color.FromRgb(0xFF, 0x8F, 0xB8);
                AccentDeep = Color.FromRgb(0xD8, 0x4E, 0x83);
                Lavender = Color.FromRgb(0xFF, 0xC4, 0xD9);
                NightBase = Color.FromRgb(0x1B, 0x0D, 0x16);
                break;
            default:
                // 昔涟粉
                Accent = Color.FromRgb(0xF5, 0xA8, 0xC9);
                AccentDeep = Color.FromRgb(0xE0, 0x71, 0x9B);
                Lavender = Color.FromRgb(0xB7, 0x9C, 0xFF);
                NightBase = Color.FromRgb(0x15, 0x10, 0x1D);
                break;
        }

        // 让已经显示出来的控件也吃到新画刷：重建一遍 Fluent 主题字典，
        // Changed 钩子会把昔涟色板重新压回去，不会回退成默认深色。
        try
        {
            ApplicationThemeManager.Apply(ApplicationTheme.Dark);
        }
        catch
        {
            // 换不动就只更新字典，下次启动生效
        }

        Apply();
    }

    /// <summary>
    /// 应用昔涟配色。必须在 UI 线程调用，且应在 ApplicationThemeManager.Apply 之后。
    /// </summary>
    public static void Apply()
    {
        if (Application.Current is not { } app)
        {
            return;
        }

        if (!app.Dispatcher.CheckAccess())
        {
            app.Dispatcher.Invoke(Apply);
            return;
        }

        var res = app.Resources;

        // ── 系统强调色（Color 与 Brush 都要写，Fluent 模板两种都会取） ──
        Set(res, "SystemAccentColor", Accent);
        Set(res, "SystemAccentColorPrimary", AccentDeep);
        Set(res, "SystemAccentColorSecondary", Lavender);
        Set(res, "SystemAccentColorTertiary", Color.FromRgb(0xFF, 0xD9, 0xE9));

        Set(res, "AccentFillColorDefaultBrush", Brush(Accent));
        Set(res, "AccentFillColorSecondaryBrush", Brush(Accent, 0xE6));
        Set(res, "AccentFillColorTertiaryBrush", Brush(Accent, 0xA6));
        Set(res, "AccentFillColorDisabledBrush", Brush(Accent, 0x3D));
        Set(res, "AccentTextFillColorPrimaryBrush", Brush(Color.FromRgb(0x2B, 0x12, 0x20)));
        Set(res, "AccentTextFillColorSecondaryBrush", Brush(Color.FromRgb(0x5A, 0x2B, 0x44)));
        Set(res, "AccentTextFillColorTertiaryBrush", Brush(Color.FromRgb(0x7A, 0x3A, 0x57)));

        // ── 应用底色 ──
        Set(res, "ApplicationBackgroundBrush", Brush(Color.FromRgb(0x1A, 0x12, 0x24)));
        Set(res, "SolidBackgroundFillColorBaseBrush", Brush(NightBase));
        Set(res, "SolidBackgroundFillColorSecondaryBrush", Brush(Color.FromRgb(0x1C, 0x15, 0x26)));
        Set(res, "SolidBackgroundFillColorTertiaryBrush", Brush(Color.FromRgb(0x25, 0x1B, 0x31)));
        Set(res, "SolidBackgroundFillColorQuarternaryBrush", Brush(Color.FromRgb(0x2F, 0x23, 0x39)));
        Set(res, "SolidBackgroundFillColorTransparentBrush", Brush(NightBase, 0x00));
        Set(res, "SolidBackgroundFillColorTransparentAcrylicBrush", Brush(NightBase, 0xA6));

        // ── 控件填充 ──
        Set(res, "ControlFillColorDefaultBrush", Brush(Colors.White, 0x0E));
        Set(res, "ControlFillColorSecondaryBrush", Brush(Colors.White, 0x16));
        Set(res, "ControlFillColorTertiaryBrush", Brush(Colors.White, 0x0A));
        Set(res, "ControlFillColorQuarternaryBrush", Brush(Colors.White, 0x05));
        Set(res, "ControlFillColorDisabledBrush", Brush(Colors.White, 0x0B));
        Set(res, "ControlFillColorInputActiveBrush", Brush(Color.FromRgb(0x2A, 0x1F, 0x38)));

        // ── 描边 ──
        Set(res, "ControlStrokeColorDefaultBrush", Brush(Color.FromRgb(0xF5, 0xD9, 0xE8), 0x1F));
        Set(res, "ControlStrokeColorSecondaryBrush", Brush(Color.FromRgb(0xF5, 0xD9, 0xE8), 0x14));
        Set(res, "ControlStrokeColorTertiaryBrush", Brush(Color.FromRgb(0xF5, 0xD9, 0xE8), 0x10));
        Set(res, "DividerStrokeColorDefaultBrush", Brush(Accent, 0x1F));
        Set(res, "FocusStrokeColorOuterBrush", Brush(Accent));
        Set(res, "FocusStrokeColorInnerBrush", Brush(Color.FromRgb(0x1A, 0x12, 0x24)));

        // ── 卡片 / 弹出层 ──
        Set(res, "CardBackgroundFillColorDefaultBrush", Brush(Color.FromRgb(0x0E, 0x09, 0x12), 0x73));
        Set(res, "CardBackgroundFillColorSecondaryBrush", Brush(Color.FromRgb(0x0E, 0x09, 0x12), 0x52));
        Set(res, "CardStrokeColorDefaultBrush", Brush(Accent, 0x33));
        Set(res, "CardStrokeColorDefaultSolidBrush", Brush(Color.FromRgb(0x2A, 0x1E, 0x33)));
        Set(res, "MenuFlyoutPresenterBackgroundBrush", Brush(Color.FromRgb(0x1C, 0x15, 0x26), 0xF2));
        Set(res, "MenuFlyoutPresenterBorderBrush", Brush(Accent, 0x33));
        Set(res, "FlyoutPresenterBackgroundBrush", Brush(Color.FromRgb(0x1C, 0x15, 0x26), 0xF2));
        Set(res, "FlyoutPresenterBorderBrush", Brush(Accent, 0x33));
        Set(res, "ToolTipBackgroundBrush", Brush(Color.FromRgb(0x1C, 0x15, 0x26), 0xF2));
        Set(res, "ToolTipBorderBrush", Brush(Accent, 0x33));

        // ── 文本 ──
        var text = Color.FromRgb(0xFF, 0xF5, 0xFA);
        Set(res, "TextFillColorPrimaryBrush", Brush(text));
        Set(res, "TextFillColorSecondaryBrush", Brush(text, 0xC9));
        Set(res, "TextFillColorTertiaryBrush", Brush(Color.FromRgb(0xF2, 0xE4, 0xF0), 0x8F));
        Set(res, "TextFillColorDisabledBrush", Brush(Color.FromRgb(0xF2, 0xE4, 0xF0), 0x5A));
        Set(res, "TextFillColorInverseBrush", Brush(Color.FromRgb(0x1A, 0x12, 0x24)));
        Set(res, "TextOnAccentFillColorPrimaryBrush", Brush(Color.FromRgb(0x2B, 0x12, 0x20)));
        Set(res, "TextControlSelectionHighlightColorBrush", Brush(Accent, 0x66));

        // ── 输入框 / 按钮 ──
        Set(res, "TextControlBackgroundBrush", Brush(Colors.White, 0x0E));
        Set(res, "TextControlBackgroundFocusedBrush", Brush(Color.FromRgb(0x2A, 0x1F, 0x38)));
        Set(res, "TextControlBorderBrush", Brush(Color.FromRgb(0xF5, 0xD9, 0xE8), 0x22));
        Set(res, "TextControlBorderBrushFocusedBrush", Brush(Accent));
        Set(res, "TextControlForegroundBrush", Brush(text));
        Set(res, "TextControlPlaceholderForegroundBrush", Brush(Color.FromRgb(0xF2, 0xE4, 0xF0), 0x7F));

        Set(res, "ButtonBackgroundPointerOverBrush", Brush(Accent, 0x18));
        Set(res, "ButtonBackgroundPressedBrush", Brush(Accent, 0x28));
        Set(res, "ButtonBorderBrush", Brush(Color.FromRgb(0xF5, 0xD9, 0xE8), 0x22));
        Set(res, "ButtonBorderBrushPointerOverBrush", Brush(Accent, 0x44));
        Set(res, "ButtonBorderBrushPressedBrush", Brush(AccentDeep, 0x66));
        Set(res, "ButtonForegroundBrush", Brush(text));
        Set(res, "ButtonForegroundPressedBrush", Brush(Accent));

        // ── 开关 / 滑块 / 进度 ──
        Set(res, "ToggleSwitchFillOnBrush", Brush(Accent));
        Set(res, "ToggleSwitchFillOnPointerOverBrush", Brush(Color.FromRgb(0xFF, 0xB9, 0xD4)));
        Set(res, "ToggleSwitchFillOnPressedBrush", Brush(AccentDeep));
        Set(res, "ToggleSwitchStrokeOnBrush", Brush(Accent));
        Set(res, "SliderTrackFillBrush", Brush(Accent, 0x33));
        Set(res, "SliderTrackValueFillBrush", Brush(Accent));
        Set(res, "SliderThumbBackgroundBrush", Brush(Accent));
        Set(res, "ProgressBarForegroundBrush", Brush(Accent));
        Set(res, "ProgressBarBackgroundBrush", Brush(Color.FromRgb(0xF5, 0xD9, 0xE8), 0x1F));

        // ── 语义色（成功/警告/错误保留可辨识度，只做色温统一） ──
        Set(res, "SystemFillColorSuccessBrush", Brush(Color.FromRgb(0x7E, 0xD9, 0xA8)));
        Set(res, "SystemFillColorCautionBrush", Brush(Color.FromRgb(0xF5, 0xC4, 0x8C)));
        Set(res, "SystemFillColorCriticalBrush", Brush(Color.FromRgb(0xF5, 0x80, 0x8C)));
        Set(res, "SystemFillColorAttentionBrush", Brush(Accent));

        // ── 自定义令牌（其它视图可直接引用） ──
        Set(res, "CyreneAccentBrush", Brush(Accent));
        Set(res, "CyreneAccentDeepBrush", Brush(AccentDeep));
        Set(res, "CyreneLavenderBrush", Brush(Lavender));
        Set(res, "CyreneNightBrush", Brush(NightBase));
        Set(res, "CyreneSurfaceBrush", Brush(Color.FromRgb(0x1C, 0x15, 0x26)));
        Set(res, "CyreneRippleGradientBrush", RippleGradient());

        EnsureHooked();
    }

    /// <summary>
    /// 用户手动切换深/浅色或系统强调色时，重新压回昔涟色板。
    /// </summary>
    private static void EnsureHooked()
    {
        if (_hooked)
        {
            return;
        }

        _hooked = true;
        ApplicationThemeManager.Changed += (_, _) =>
        {
            if (Application.Current is { } app)
            {
                app.Dispatcher.BeginInvoke(new Action(() =>
                {
                    // 主题刚被重建，稍等一拍再写入，避免和 Fluent 的加载顺序打架
                    WriteOnly();
                }));
            }
        };
    }

    /// <summary>
    /// 只重写画刷，不再递归挂事件（供主题切换回调复用）。
    /// </summary>
    private static void WriteOnly()
    {
        if (Application.Current is not { } app)
        {
            return;
        }

        var res = app.Resources;
        Set(res, "SystemAccentColor", Accent);
        Set(res, "AccentFillColorDefaultBrush", Brush(Accent));
        Set(res, "AccentFillColorSecondaryBrush", Brush(Accent, 0xE6));
        Set(res, "AccentFillColorTertiaryBrush", Brush(Accent, 0xA6));
        Set(res, "ApplicationBackgroundBrush", Brush(Color.FromRgb(0x1A, 0x12, 0x24)));
        Set(res, "SolidBackgroundFillColorBaseBrush", Brush(NightBase));
        Set(res, "ToggleSwitchFillOnBrush", Brush(Accent));
        Set(res, "ToggleSwitchStrokeOnBrush", Brush(Accent));
        Set(res, "SliderTrackValueFillBrush", Brush(Accent));
        Set(res, "SliderThumbBackgroundBrush", Brush(Accent));
        Set(res, "ProgressBarForegroundBrush", Brush(Accent));
        Set(res, "TextControlBorderBrushFocusedBrush", Brush(Accent));
        Set(res, "FocusStrokeColorOuterBrush", Brush(Accent));
        Set(res, "DividerStrokeColorDefaultBrush", Brush(Accent, 0x1F));
        Set(res, "CardStrokeColorDefaultBrush", Brush(Accent, 0x1F));
        Set(res, "CyreneAccentBrush", Brush(Accent));
    }

    private static void Set(ResourceDictionary res, string key, object value)
    {
        res[key] = value;
    }

    private static SolidColorBrush Brush(Color color, byte alpha = 0xFF)
    {
        var brush = new SolidColorBrush(Color.FromArgb(alpha, color.R, color.G, color.B));
        brush.Freeze();
        return brush;
    }

    private static LinearGradientBrush RippleGradient()
    {
        var brush = new LinearGradientBrush
        {
            StartPoint = new Point(0, 0),
            EndPoint = new Point(1, 1)
        };
        brush.GradientStops.Add(new GradientStop(Accent, 0));
        brush.GradientStops.Add(new GradientStop(Color.FromRgb(0xD7, 0x9B, 0xE8), 0.55));
        brush.GradientStops.Add(new GradientStop(Lavender, 1));
        brush.Freeze();
        return brush;
    }
}
