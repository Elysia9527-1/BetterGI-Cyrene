using System;
using System.Net.Http;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

namespace BetterGenshinImpact.Service;

/// <summary>
/// 昔涟版自建更新检查。
/// 只读 GitHub Releases 的 latest 接口，不向任何服务器上传本机信息；
/// 原版那套连官方更新服务器的 UpdateService 已经整体删除，这里也不下载更新包，
/// 只负责告诉伙伴「有新版本了」并打开下载页。
/// </summary>
public static class CyreneUpdateService
{
    public const string RepoOwner = "Elysia9527-1";
    public const string RepoName = "BetterGI-Cyrene";

    public const string ReleasesPage = $"https://github.com/{RepoOwner}/{RepoName}/releases";

    private static readonly string LatestReleaseApi =
        $"https://api.github.com/repos/{RepoOwner}/{RepoName}/releases/latest";

    private static readonly HttpClient Http = CreateClient();

    private static HttpClient CreateClient()
    {
        var client = new HttpClient { Timeout = TimeSpan.FromSeconds(12) };
        client.DefaultRequestHeaders.TryAddWithoutValidation("User-Agent", "BetterGI-Cyrene");
        client.DefaultRequestHeaders.TryAddWithoutValidation("Accept", "application/vnd.github+json");
        return client;
    }

    public sealed record ReleaseInfo(string Tag, string Name, string Body, string HtmlUrl);

    /// <summary>
    /// 取最新 Release；网络不通、被限流、仓库没发版都返回 null，调用方按「查不到」处理即可。
    /// </summary>
    public static async Task<ReleaseInfo?> GetLatestAsync(CancellationToken ct = default)
    {
        try
        {
            using var response = await Http.GetAsync(LatestReleaseApi, ct).ConfigureAwait(false);
            if (!response.IsSuccessStatusCode)
            {
                return null;
            }

            var json = await response.Content.ReadAsStringAsync(ct).ConfigureAwait(false);
            using var doc = JsonDocument.Parse(json);
            var root = doc.RootElement;

            if (!root.TryGetProperty("tag_name", out var tagElement))
            {
                return null;
            }

            return new ReleaseInfo(
                tagElement.GetString() ?? string.Empty,
                root.TryGetProperty("name", out var nameElement) ? nameElement.GetString() ?? string.Empty : string.Empty,
                root.TryGetProperty("body", out var bodyElement) ? bodyElement.GetString() ?? string.Empty : string.Empty,
                root.TryGetProperty("html_url", out var htmlElement) ? htmlElement.GetString() ?? ReleasesPage : ReleasesPage);
        }
        catch
        {
            // 断网、证书、超时都当作查不到，不打扰伙伴
            return null;
        }
    }

    /// <summary>
    /// 把 tag 里的版本段抠出来比较，例如 v0.68.0-cyrene.8 → 0.68.0-cyrene.8。
    /// </summary>
    public static bool IsNewer(string currentVersion, string latestTag)
    {
        static string Normalize(string value)
        {
            var text = value.Trim();
            if (text.StartsWith("v", StringComparison.OrdinalIgnoreCase))
            {
                text = text[1..];
            }

            var plus = text.IndexOf('+');
            return plus >= 0 ? text[..plus] : text;
        }

        var current = Normalize(currentVersion);
        var latest = Normalize(latestTag);
        if (string.IsNullOrWhiteSpace(latest))
        {
            return false;
        }

        return !string.Equals(current, latest, StringComparison.OrdinalIgnoreCase);
    }
}
