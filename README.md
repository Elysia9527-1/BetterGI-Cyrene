
## 本机构建与发布

不需要 CI 也能一条命令走完「编译 → 出包 → 传 Release」：

```
.\build-cyrene.ps1 -Version 0.68.0-cyrene.9 -Publish
```

`-Publish` 只用 `gh` 的 `repo` 权限；增量包如果已经用 `make-update-package.ps1` 生成，会一起传上去。