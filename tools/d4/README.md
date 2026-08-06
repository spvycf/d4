# D4 热键助手

Diablo IV 背包/商店自动化热键工具（Python 版）。

## 安装

需要 **Python ≥ 3.10**。

```bash
pip install -r tools/requirements-d4.txt
```

## 运行

在仓库根目录执行（需设置 `PYTHONPATH=.`）：

```bash
# Linux / macOS
PYTHONPATH=. python -m tools.d4

# Windows PowerShell（建议以管理员身份运行）
$env:PYTHONPATH="."
python -m tools.d4
```

进程启动后会阻塞等待热键；在控制台按 **Ctrl+C** 退出。

## 校准流程

1. 启动程序后，将鼠标移到目标 UI 元素上。
2. 按 **F8**（`print_pos`）打印当前鼠标坐标。
3. 将坐标填入 `tools/d4/config.yaml` 的 `buttons` 段，并根据背包格子间距调整 `grid.x_delta` / `grid.y_delta`。

未校准的按钮坐标（`0, 0`）在使用嬗变/制作神话时会报错。

## 默认热键

| 热键 | 配置键 | 功能 |
|------|--------|------|
| F8 | `print_pos` | 打印鼠标坐标 |
| F9 | `drop_items` | 仍装备（Ctrl+左键遍历背包） |
| F12 | `sell_items` | 卖装备（右键遍历背包） |
| F10 | `buy_spam` | 连点购买 |
| F6 | `shan_bian` | 批量嬗变 |
| F7 | `make_shen_hua` | 批量制作神话 |
| Esc | `cancel` | 取消当前操作 |

可在 `config.yaml` 的 `hotkeys` 段修改或设为 `null` 禁用。

## 互斥与取消

- 动作热键互斥：若已有动作在运行，再次触发会被忽略。
- **Esc** 调用 `request_cancel()`，不占用 busy 槽；进行中的动作会在下次 `sleep_ms` 检查时退出。

## 已知限制

- **游戏需在前台**，否则点击坐标无效。
- **部分环境需管理员/root 权限** 才能注册全局热键（Windows 建议管理员 PowerShell；macOS 可能需辅助功能权限或 root）。
- **`FAILSAFE=False`**：`input_backend` 将 `pydirectinput.FAILSAFE` 设为 `False`，鼠标移到屏幕角落**不会**自动中止；误触可能导致失控输入，请谨慎使用。
- 目标平台为 **Windows**；`pydirectinput` 在非 Windows 环境无法 import。

## 验收清单

以下清单用于 **Windows 实机**端到端验收。macOS/Linux 无法运行 `pydirectinput`，开发环境仅能完成文档与单元测试；未实机验证项标注 **「待用户在 Windows 实机勾选」**。

### 桌面验收（Windows，无需进游戏）

- [ ] **待用户在 Windows 实机勾选** — 启动程序（建议管理员 PowerShell），移动鼠标按 **F8**，控制台应打印当前像素坐标。
- [ ] **待用户在 Windows 实机勾选** — 临时将 `config.yaml` 中 `grid.rows` / `grid.cols` 改小，触发 **F12** 卖装，确认网格遍历范围符合预期。
- [ ] **待用户在 Windows 实机勾选** — 卖装进行中按 **Esc**，动作应在下一次 `sleep_ms` 检查时中断。
- [ ] **待用户在 Windows 实机勾选** — 触发 **F9** 仍装后按 **Esc** 中断，打开记事本测试 **Ctrl** 是否粘滞（应能正常组合键，无一直按住现象）。

### 游戏内验收（Windows + D4 前台）

- [ ] **待用户在 Windows 实机勾选** — 用 **F8** 校准 `grid.x_delta` / `grid.y_delta` 及 `buttons` 下四个固定按钮坐标（`chong_su`、`shan_bian`、`make_shen_hua`、`clear`）。
- [ ] **待用户在 Windows 实机勾选** — **仍装**（F9）：Ctrl+左键遍历背包，行为对齐原 `d4.lua`。
- [ ] **待用户在 Windows 实机勾选** — **卖装**（F12）：右键遍历背包。
- [ ] **待用户在 Windows 实机勾选** — **连点**（F10）：在目标 UI 连点购买。
- [ ] **待用户在 Windows 实机勾选** — **嬗变**（F6）：批量嬗变流程完整跑通。
- [ ] **待用户在 Windows 实机勾选** — **神话**（F7）：批量制作神话流程完整跑通。
