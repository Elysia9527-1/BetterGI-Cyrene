using System;
using System.IO;
using System.Net.Http;
using System.Net.Http.Json;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Media;
using BetterGenshinImpact.Service.Interface;

namespace BetterGenshinImpact.Service;

/// <summary>
/// 昔涟语音：把界面上的关键节点念出来。
/// 底层走本机的 GPT-SoVITS v2ProPlus（默认 127.0.0.1:9880），不在本地就不会发声，也不影响任何功能。
/// 念白一律「说了就忘」——失败、超时、服务没开都静默跳过。
/// </summary>
public static class CyreneVoiceService
{
    private static readonly HttpClient Http = new() { Timeout = TimeSpan.FromSeconds(20) };

    /// <summary>播音串行化，避免两句叠在一起。</summary>
    private static readonly SemaphoreSlim Gate = new(1, 1);

    private static MediaPlayer? _player;

    /// <summary>不阻塞调用方，界面事件里直接调这个。</summary>
    public static void Say(string text, bool force = false)
    {
        _ = SayAsync(text);
    }

    public static async Task SayAsync(string text, CancellationToken ct = default)
    {
        if (string.IsNullOrWhiteSpace(text))
        {
            return;
        }

        var config = App.GetService<IConfigService>()?.Get()?.CommonConfig;
        if (config is null || !config.CyreneVoiceEnabled)
        {
            return;
        }

        if (string.IsNullOrWhiteSpace(config.CyreneVoiceRefAudioPath)
            || !File.Exists(config.CyreneVoiceRefAudioPath))
        {
            // 参考音频没配好就不说话，配置页会提示
            return;
        }

        await Gate.WaitAsync(ct).ConfigureAwait(false);
        string? tempFile = null;
        try
        {
            var payload = new
            {
                text,
                text_lang = "zh",
                ref_audio_path = config.CyreneVoiceRefAudioPath,
                prompt_text = config.CyreneVoicePromptText,
                prompt_lang = string.IsNullOrWhiteSpace(config.CyreneVoicePromptLang) ? "zh" : config.CyreneVoicePromptLang,
                text_split_method = "cut5",
                batch_size = 1,
                media_type = "wav",
                streaming_mode = false
            };

            var baseUrl = string.IsNullOrWhiteSpace(config.CyreneVoiceBaseUrl)
                ? "http://127.0.0.1:9880"
                : config.CyreneVoiceBaseUrl.TrimEnd('/');

            using var response = await Http.PostAsJsonAsync($"{baseUrl}/tts", payload, ct).ConfigureAwait(false);
            if (!response.IsSuccessStatusCode)
            {
                return;
            }

            var bytes = await response.Content.ReadAsByteArrayAsync(ct).ConfigureAwait(false);
            if (bytes.Length == 0)
            {
                return;
            }

            tempFile = Path.Combine(Path.GetTempPath(), $"cyrene-voice-{Guid.NewGuid():N}.wav");
            await File.WriteAllBytesAsync(tempFile, bytes, ct).ConfigureAwait(false);

            await PlayAsync(tempFile, ct).ConfigureAwait(false);
        }
        catch
        {
            // 念白失败不打扰伙伴
        }
        finally
        {
            Gate.Release();
            if (tempFile is not null)
            {
                try
                {
                    File.Delete(tempFile);
                }
                catch
                {
                    // 文件被占用就留给系统清理
                }
            }
        }
    }

    private static Task PlayAsync(string path, CancellationToken ct)
    {
        var tcs = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);

        void Play()
        {
            try
            {
                Stop();
                var player = new MediaPlayer();
                _player = player;
                player.MediaEnded += (_, _) => tcs.TrySetResult();
                player.MediaFailed += (_, _) => tcs.TrySetResult();
                player.Open(new Uri(path, UriKind.Absolute));
                player.Play();
                // 兜底：8 秒还没结束就当它播完了，别把队列卡住
                _ = Task.Delay(TimeSpan.FromSeconds(8), ct).ContinueWith(_ => tcs.TrySetResult(), TaskScheduler.Default);
            }
            catch
            {
                tcs.TrySetResult();
            }
        }

        var dispatcher = System.Windows.Application.Current?.Dispatcher;
        if (dispatcher is null)
        {
            Play();
        }
        else
        {
            dispatcher.Invoke(Play);
        }

        return tcs.Task;
    }

    private static void Stop()
    {
        if (_player is null)
        {
            return;
        }

        try
        {
            _player.Stop();
            _player.Close();
        }
        catch
        {
            // 忽略
        }

        _player = null;
    }
}
