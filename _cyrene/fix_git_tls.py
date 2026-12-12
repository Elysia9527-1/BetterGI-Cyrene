# -*- coding: utf-8 -*-
"""把 ScriptRepoUpdater 的 git 通道改成：分支自适应 + 代理/直连双通道兜底。"""
from pathlib import Path

path = Path(r"E:\bgi-src\BetterGenshinImpact\Core\Script\ScriptRepoUpdater.cs")
src = path.read_text(encoding="utf-8")

# ── 1. 1003-1028：远程引用列举改用兜底通道，分支名自适应 ──────────────────
old_block = """                    // 直接获取远程分支的 Commit SHA
                    var remoteReferences = repo.Network.ListReferences(repoUrl, CreateCredentialsHandler(), GitProxy.Create(AppProxy, repoUrl));
                    var remoteBranch = remoteReferences.FirstOrDefault(r => r.CanonicalName == "refs/heads/release");

                    if (remoteBranch == null)
                    {
                        throw new Exception("未找到远程release分支");
                    }

                    var remoteCommitSha = remoteBranch.TargetIdentifier;
                    var currentCommitSha = repo.Branches["release"]?.Tip?.Sha;

                    // 比较本地和远程commit
                    if (currentCommitSha == remoteCommitSha)
                    {
                        _logger.LogInformation("本地仓库已是最新版本，无需更新");
                        updated = false;
                    }
                    else
                    {
                        _logger.LogInformation($"检测到远程更新: 本地 {currentCommitSha?[..7] ?? "无"} -> 远程 {remoteCommitSha[..7]}");
                        repo?.Dispose();
                        repo = null;
                        CloneRepository(repoUrl, repoPath, "release", onCheckoutProgress);
                        updated = true;
                    }"""

new_block = """                    // 直接获取远程分支的 Commit SHA（列举失败会在内部换一种连接方式重试）
                    var remoteReferences = ListRemoteReferencesWithFallback(repoUrl);
                    var remoteBranch = PickBranchReference(remoteReferences);

                    if (remoteBranch == null)
                    {
                        throw new Exception("远程仓库里没有可用的分支");
                    }

                    var remoteBranchName = remoteBranch.CanonicalName["refs/heads/".Length..];
                    var remoteCommitSha = remoteBranch.TargetIdentifier;
                    var currentCommitSha = repo.Branches[remoteBranchName]?.Tip?.Sha;

                    // 比较本地和远程commit
                    if (currentCommitSha == remoteCommitSha)
                    {
                        _logger.LogInformation("本地仓库已是最新版本，无需更新");
                        updated = false;
                    }
                    else
                    {
                        _logger.LogInformation($"检测到远程更新: 本地 {currentCommitSha?[..7] ?? "无"} -> 远程 {remoteCommitSha[..7]}");
                        repo?.Dispose();
                        repo = null;
                        CloneRepository(repoUrl, repoPath, remoteBranchName, onCheckoutProgress);
                        updated = true;
                    }"""

assert old_block in src, "1003 区块没匹配上"
src = src.replace(old_block, new_block, 1)

# ── 2. 分支名常量与解析、远程引用兜底 ─────────────────────────────────────
anchor = """    private static void SimpleCloneRepository(string repoUrl, string repoPath,
        CheckoutProgressHandler? onCheckoutProgress)
    {"""

helpers = """    /// <summary>候选分支名：上游用 release，自建仓库多是 main / master</summary>
    private static readonly string[] PreferredBranchNames = ["release", "main", "master"];

    /// <summary>
    /// 从远程引用里挑一个可用分支：先 release、再 main、master，最后随便取一个
    /// </summary>
    private static Reference? PickBranchReference(IEnumerable<Reference> references)
    {
        var heads = references
            .Where(r => r.CanonicalName.StartsWith("refs/heads/", StringComparison.Ordinal))
            .ToList();
        if (heads.Count == 0)
        {
            return null;
        }

        foreach (var name in PreferredBranchNames)
        {
            var hit = heads.FirstOrDefault(r => r.CanonicalName == $"refs/heads/{name}");
            if (hit != null)
            {
                return hit;
            }
        }

        return heads[0];
    }

    /// <summary>
    /// 列举远程引用；按“网络与代理”设置失败后自动换直连 / 系统代理再试
    /// </summary>
    private IEnumerable<Reference> ListRemoteReferencesWithFallback(string repoUrl)
    {
        Exception? lastError = null;
        foreach (var proxyOptions in GitProxy.CreateCandidates(AppProxy, repoUrl))
        {
            try
            {
                return Repository.ListRemoteReferences(repoUrl, CreateCredentialsHandler(), proxyOptions).ToList();
            }
            catch (Exception ex)
            {
                lastError = ex;
                _logger.LogWarning(ex, "列举远程引用失败（{Mode}），换一种连接方式重试", GitProxy.Describe(proxyOptions));
            }
        }

        throw lastError ?? new Exception("列举远程引用失败");
    }

    /// <summary>
    /// 探测远程仓库实际使用的分支名，探测不出来就用调用方给的默认值
    /// </summary>
    private string ResolveRemoteBranchName(string repoUrl, string preferred)
    {
        try
        {
            var branch = PickBranchReference(ListRemoteReferencesWithFallback(repoUrl));
            if (branch == null)
            {
                return preferred;
            }

            var name = branch.CanonicalName["refs/heads/".Length..];
            if (name != preferred)
            {
                _logger.LogInformation("脚本仓库分支使用 {Branch}（默认 {Preferred}）", name, preferred);
            }

            return name;
        }
        catch (Exception ex)
        {
            _logger.LogWarning(ex, "探测脚本仓库分支失败，沿用 {Branch}", preferred);
            return preferred;
        }
    }

    private static void SimpleCloneRepository(string repoUrl, string repoPath,
        CheckoutProgressHandler? onCheckoutProgress)
    {"""

assert anchor in src, "SimpleCloneRepository 锚点没匹配上"
src = src.replace(anchor, helpers, 1)

# ── 3. CloneRepository：拆出单次尝试，外壳做代理兜底 ─────────────────────
old_clone = """    private void CloneRepository(string repoUrl, string repoPath, string branchName, CheckoutProgressHandler? onCheckoutProgress,
        CancellationToken ct = default)
    {
        DirectoryHelper.DeleteReadOnlyDirectory(repoPath);"""

new_clone = """    private void CloneRepository(string repoUrl, string repoPath, string branchName, CheckoutProgressHandler? onCheckoutProgress,
        CancellationToken ct = default)
    {
        branchName = ResolveRemoteBranchName(repoUrl, branchName);

        Exception? lastError = null;
        foreach (var proxyOptions in GitProxy.CreateCandidates(AppProxy, repoUrl))
        {
            ct.ThrowIfCancellationRequested();
            try
            {
                CloneRepositoryOnce(repoUrl, repoPath, branchName, onCheckoutProgress, ct, proxyOptions);
                return;
            }
            catch (OperationCanceledException)
            {
                throw;
            }
            catch (Exception ex)
            {
                lastError = ex;
                _logger.LogWarning(ex, "克隆脚本仓库失败（{Mode}），换一种连接方式重试", GitProxy.Describe(proxyOptions));
                DirectoryHelper.DeleteReadOnlyDirectory(repoPath);
            }
        }

        throw lastError ?? new Exception($"克隆脚本仓库失败：{repoUrl}");
    }

    /// <summary>
    /// 用指定连接方式克隆一次（只检出 repo.json）
    /// </summary>
    private void CloneRepositoryOnce(string repoUrl, string repoPath, string branchName, CheckoutProgressHandler? onCheckoutProgress,
        CancellationToken ct, ProxyOptions proxyOptions)
    {
        DirectoryHelper.DeleteReadOnlyDirectory(repoPath);"""

assert old_clone in src, "CloneRepository 头没匹配上"
src = src.replace(old_clone, new_clone, 1)

# 单次克隆里的代理设置改成用传入的 proxyOptions
old_fetch = """            var fetchOptions = new FetchOptions
            {
                TagFetchMode = TagFetchMode.None,
                Depth = 1, // 浅拉取，只获取最新的提交
                CredentialsProvider = CreateCredentialsHandler(), // 添加凭据处理器
                OnTransferProgress = progress =>
                {
                    onCheckoutProgress?.Invoke($"拉取对象 {progress.ReceivedObjects}/{progress.TotalObjects}", progress.ReceivedObjects, progress.TotalObjects);
                    return !ct.IsCancellationRequested;
                }
            };
            // 代理按“网络与代理”设置：默认直连，与原先无视本地代理的行为一致；只有自定义代理时才经代理拉取
            GitProxy.Apply(fetchOptions.ProxyOptions, AppProxy, repoUrl);"""

new_fetch = """            var fetchOptions = new FetchOptions
            {
                TagFetchMode = TagFetchMode.None,
                Depth = 1, // 浅拉取，只获取最新的提交
                CredentialsProvider = CreateCredentialsHandler(), // 添加凭据处理器
                ProxyOptions = proxyOptions, // 由外层在直连 / 代理之间轮换
                OnTransferProgress = progress =>
                {
                    onCheckoutProgress?.Invoke($"拉取对象 {progress.ReceivedObjects}/{progress.TotalObjects}", progress.ReceivedObjects, progress.TotalObjects);
                    return !ct.IsCancellationRequested;
                }
            };"""

assert old_fetch in src, "fetchOptions 区块没匹配上"
src = src.replace(old_fetch, new_fetch, 1)

path.write_text(src, encoding="utf-8")
print("ScriptRepoUpdater.cs 改写完成")
