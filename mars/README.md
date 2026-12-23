# mars/ 目录总说明

whisperX → Mars HTHPCC 移植新增的全部内容集中于此目录。上游源码树
（`whisperx/`、`tests/`、`pyproject.toml`）保持原始结构，仅按 AGENTS.md §1 所述做
最小改动（torch 家族 pin 放宽 + 运行环境三件修复固化于 `scripts/`）。

## 目录内容

| 路径 | 用途 |
|---|---|
| `README.md` | 本文件 — mars/ 目录总说明 |
| `QUICK_START.md` | 详细编译/安装/验证/运行步骤（根 README §5/6/7 只留代码块） |
| `ENV.md` | 离线真机环境快照（SDK/torch 家族/triton/ct2/wheelhouse/资产） |
| `PERF.md` | 性能基准与实测数据（transcribe/alignment/CLI 加速比） |
| `PROMPT.md` | 完整提示词（根 README「提示词」节入口） |
| `docs/` | 逐项支持清单、PORT-HISTORY（版本移植记录）、KNOWN-ISSUES、PORT-DIFF（上游差异）、UPSTREAM-TRACK |
| `reports/` | 五类覆盖总结清单（§5A：api-coverage / cli-coverage，四态） |
| `samples/` | Demo 案例（一案例一文件夹：可运行入口 + 数据 + 结果 + 案例 README） |
| `tests/` | 真机验证脚本（`run_all.sh` 一键复现；实测数据见 AGENTS §6） |
| `scripts/` | `install_deps.sh`（离线六步）/ `env_mars.sh`（HPCC 环境）/ `patch_torch_inductor_hpcc.sh` / `ffmpeg-wrapper.sh` / `list_api.py` |
| `requirements.txt` | 依赖单一事实源（精确版本，含 torch 家族 mars 版本偏差注释） |
| `README.orig.md` | 上游 README 备份 |

## 与根目录的分工

- **根 `README.md`**：十节总览（§5 规范）；编译/验证/运行只留可直接复制的代码块。
- **根 `AGENTS.md`**：约束/条件/过程/踩坑/真机验证数据（§6 规范）；仓内 mars 版本标识
  与 SDK 版本号的唯一载体（README 禁 SDK 版本号）。
- **本目录（mars/）**：移植工程明细产物（清单/记录/基准/案例/测试脚本/依赖清单）。

## 维护

- 规范载体：`mars-hpcc-github` 技能（README 十节 / AGENTS 八节 / 五类覆盖四态 /
  禁串审计 / 发布 SOP / Gitee 镜像 / Projects 回写）。
- 真机方法论：`mars-hpcc-offline-build`（离线 venv 安装 / gpu-run.sh 排队 / ht-smi 清场）。
- 红线：本目录一切文件不含厂商标识 / GPU 型号 / 运维凭据；mars/ 允许含 SDK 版本号
  （§5.2 例外，README 除外）。