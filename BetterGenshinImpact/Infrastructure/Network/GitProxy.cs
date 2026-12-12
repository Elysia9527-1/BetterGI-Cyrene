using System;
using System.Collections.Generic;
using LibGit2Sharp;

namespace BetterGenshinImpact.Infrastructure.Network;

/// <summary>
/// 把网络设置套用到 LibGit2Sharp 的代理选项。
/// 首选按“网络与代理”设置：自定义代理走自填地址，跟随系统走系统代理，不使用代理则直连；
/// 另外给出兜底顺序，libgit2 自带的 TLS 栈遇到系统代理（Clash 之类）时直连经常报
/// “could not decrypt tls message”，换成代理再试一次通常就通了，反过来也一样。
/// </summary>
public static class GitProxy
{
    /// <summary>
    /// 按网络设置修改代理选项
    /// </summary>
    /// <param name="options">FetchOptions、CloneOptions 等携带的代理选项</param>
    /// <param name="proxy">程序代理；为 null 时直连</param>
    /// <param name="repoUrl">仓库地址</param>
    public static void Apply(ProxyOptions options, AppWebProxy? proxy, string repoUrl)
    {
        options.ProxyType = ProxyType.None;
        options.Url = null;
        if (proxy is null || !Uri.TryCreate(repoUrl, UriKind.Absolute, out var repoUri))
        {
            return;
        }

        if (proxy.GetCustomProxy(repoUri) is { } customUri)
        {
            options.ProxyType = ProxyType.Specified;
            options.Url = customUri.ToString();
            return;
        }

        // 跟随系统代理时也把系统代理交给 libgit2，而不是一律直连
        if (TryGetSystemProxy(proxy, repoUri, out var systemUri))
        {
            options.ProxyType = ProxyType.Specified;
            options.Url = systemUri.ToString();
        }
    }

    /// <summary>
    /// 生成新的代理选项
    /// </summary>
    public static ProxyOptions Create(AppWebProxy? proxy, string repoUrl)
    {
        var options = new ProxyOptions();
        Apply(options, proxy, repoUrl);
        return options;
    }

    /// <summary>
    /// 依次尝试的连接方式：先按设置，再直连，最后系统代理（重复的会去掉）
    /// </summary>
    public static IReadOnlyList<ProxyOptions> CreateCandidates(AppWebProxy? proxy, string repoUrl)
    {
        var candidates = new List<ProxyOptions>();
        var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        void Add(ProxyOptions options)
        {
            var key = options.ProxyType == ProxyType.Specified ? "proxy:" + options.Url : "direct";
            if (seen.Add(key))
            {
                candidates.Add(options);
            }
        }

        Add(Create(proxy, repoUrl));
        Add(new ProxyOptions { ProxyType = ProxyType.None });

        if (proxy is not null && Uri.TryCreate(repoUrl, UriKind.Absolute, out var repoUri)
                             && TryGetSystemProxy(proxy, repoUri, out var systemUri))
        {
            Add(new ProxyOptions { ProxyType = ProxyType.Specified, Url = systemUri.ToString() });
        }

        return candidates;
    }

    /// <summary>
    /// 给日志用的连接方式描述
    /// </summary>
    public static string Describe(ProxyOptions options)
    {
        return options.ProxyType == ProxyType.Specified ? $"代理 {options.Url}" : "直连";
    }

    /// <summary>
    /// 取系统代理；libgit2 只支持 http 代理，socks 一律忽略
    /// </summary>
    private static bool TryGetSystemProxy(AppWebProxy proxy, Uri repoUri, out Uri? systemUri)
    {
        systemUri = null;
        var candidate = proxy.GetProxy(repoUri);
        if (candidate is null || string.IsNullOrEmpty(candidate.Host))
        {
            return false;
        }

        if (!string.Equals(candidate.Scheme, Uri.UriSchemeHttp, StringComparison.OrdinalIgnoreCase)
            && !string.Equals(candidate.Scheme, Uri.UriSchemeHttps, StringComparison.OrdinalIgnoreCase))
        {
            return false;
        }

        systemUri = candidate;
        return true;
    }
}
