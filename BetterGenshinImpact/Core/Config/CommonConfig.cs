using BetterGenshinImpact.Helpers;
using CommunityToolkit.Mvvm.ComponentModel;
using System;
using System.Collections.Generic;
using System.Windows.Media;
using Wpf.Ui.Controls;

namespace BetterGenshinImpact.Core.Config;

/// <summary>
/// 主题类型配置
/// </summary>
public enum ThemeType
{
    DarkNone,
    DarkMica,
    DarkAcrylic,
    LightNone,
    LightMica,
    LightAcrylic,
}


/// <summary>
///     遮罩窗口配置
/// </summary>
[Serializable]
public partial class CommonConfig : ObservableObject
{
    /// <summary>
    ///     是否启用遮罩窗口
    /// </summary>
    [ObservableProperty]
    private bool _screenshotEnabled;

    /// <summary>
    ///     UID遮盖是否启用
    /// </summary>
    [ObservableProperty]
    private bool _screenshotUidCoverEnabled = true;

    /// <summary>
    ///     是否保存奖励识别调试截图
    /// </summary>
    [ObservableProperty]
    private bool _rewardRecognitionScreenshotEnabled;

    /// <summary>
    ///     退出时最小化至托盘
    /// </summary>
    [ObservableProperty]
    private bool _exitToTray;

    /// <summary>
    /// 当前主题类型（新版主题）
    /// </summary>
    [ObservableProperty]
    private ThemeType _currentThemeType = OsVersionHelper.IsWindows11_22523_OrGreater ? ThemeType.DarkMica : ThemeType.DarkNone;

    /// <summary>
    /// 主题（旧版主题，兼容性保留）
    /// </summary>
    [ObservableProperty]
    private WindowBackdropType _currentBackdropType = WindowBackdropType.Mica;

    /// <summary>
    /// 是否启用主窗口自定义背景图（未自定义时展示内置的昔涟星空背景）
    /// </summary>
    [ObservableProperty]
    private bool _mainBackgroundEnabled = true;

    /// <summary>
    /// 主窗口自定义背景图路径，空字符串表示未设置
    /// </summary>
    [ObservableProperty]
    private string _mainBackgroundImagePath = string.Empty;

    /// <summary>
    /// 主窗口背景图不透明度，数值越小背景越淡，文字越清晰
    /// </summary>
    [ObservableProperty]
    private double _mainBackgroundOpacity = 0.62;

    /// <summary>
    /// 主窗口背景图拉伸模式
    /// </summary>
    [ObservableProperty]
    private Stretch _mainBackgroundStretch = Stretch.UniformToFill;

    /// <summary>
    /// 是否是第一次运行
    /// </summary>
    [ObservableProperty]
    private bool _isFirstRun = true;

    /// <summary>
    /// 这个版本是否运行过
    /// </summary>
    [ObservableProperty]
    private string _runForVersion = string.Empty;

    /// <summary>
    /// 一个设备只运行一次的已运行设备ID列表
    /// </summary>
    [ObservableProperty]
    private List<string> _onceHadRunDeviceIdList = new();
    
    
    /// <summary>
    /// 当前看过的兑换码推送版本
    /// </summary>
    [ObservableProperty]
    private string _redeemCodeFeedsUpdateVersion = "20251013";

    /// <summary>
    /// 国服兑换码更新是否允许通知（昔涟版：默认关闭，界面入口已移除）
    /// </summary>
    [ObservableProperty]
    private bool _redeemCodeCnFeedsNotificationEnabled;

    /// <summary>
    /// 国际服兑换码更新是否允许通知
    /// </summary>
    [ObservableProperty]
    private bool _redeemCodeGlobalFeedsNotificationEnabled;

    /// <summary>
    /// 当前看过的国际服兑换码推送版本
    /// </summary>
    [ObservableProperty]
    private string _redeemCodeGlobalFeedsUpdateVersion = string.Empty;

    // ===== 昔涟版：语音联动 / 每日定时 / 皮肤 =====

    /// <summary>
    ///     昔涟语音：启动、停止、任务完成时念一句（依赖本机 GPT-SoVITS 服务）
    /// </summary>
    [ObservableProperty]
    private bool _cyreneVoiceEnabled;

    /// <summary>
    ///     语音服务的地址，默认本机 9880
    /// </summary>
    [ObservableProperty]
    private string _cyreneVoiceBaseUrl = "http://127.0.0.1:9880";

    /// <summary>
    ///     参考音频路径（GPT-SoVITS 的 ref_audio_path），空则不发声音
    /// </summary>
    [ObservableProperty]
    private string _cyreneVoiceRefAudioPath = string.Empty;

    /// <summary>
    ///     参考音频对应的文本
    /// </summary>
    [ObservableProperty]
    private string _cyreneVoicePromptText = string.Empty;

    /// <summary>
    ///     参考音频语种
    /// </summary>
    [ObservableProperty]
    private string _cyreneVoicePromptLang = "zh";

    /// <summary>
    ///     每日定时跑一次往昔循环
    /// </summary>
    [ObservableProperty]
    private bool _cyreneDailyTaskEnabled;

    /// <summary>
    ///     定时时间，24 小时制 HH:mm
    /// </summary>
    [ObservableProperty]
    private string _cyreneDailyTaskTime = "06:00";

    /// <summary>
    ///     皮肤：cyrene（昔涟粉）/ starfield（星夜）/ plain（素白）
    /// </summary>
    [ObservableProperty]
    private string _cyreneSkin = "cyrene";
}
