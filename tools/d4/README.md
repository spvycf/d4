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

启动后会打开 **GUI 配置窗口**，后台全局热键仍生效；关闭窗口即退出程序。

### GUI 功能

- **热键区**：每行动作可「捕获」单键或「清除」绑定；清除「急停」会二次确认。
- **节奏与网格**：编辑 `key_interval_ms`、`loop_interval_ms`、`buy_click_count` 及背包格子参数。
- **按钮坐标**：每行 X/Y 可手填，或点「读取鼠标」从当前光标写入（需 Windows + `pydirectinput`）。
- **保存并热更新**：校验通过后写入 `config.yaml` 并立即 `rebind` 新热键。
- **从文件重载**：丢弃未保存修改，从磁盘重新加载并热更新。
- **动作进行中不可保存/重载**：若已有热键动作在跑，需先等其结束或按急停。

## 校准流程

1. 启动程序，在 GUI「按钮坐标」区将鼠标移到目标 UI 元素上，点「读取鼠标」写入 X/Y。
2. 也可按 **F8**（`print_pos`）在控制台打印当前鼠标坐标，再手动填入 GUI 或 `config.yaml`。
3. 根据背包格子间距调整 `grid.x_delta` / `grid.y_delta`，点「保存并热更新」生效。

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

### GUI 验收（Windows）

- [ ] **待用户在 Windows 实机勾选** — 在 GUI 将卖装热键 **F12** 改为其它键并「保存并热更新」：旧 **F12** 不再触发卖装，新键立即生效，无需重启进程。
- [ ] **待用户在 Windows 实机勾选** — 在「按钮坐标」行点「读取鼠标」写入 X/Y 并保存，`config.yaml` 中对应按钮坐标与当前光标像素一致。
- [ ] **待用户在 Windows 实机勾选** — 触发卖装等动作执行中点「保存并热更新」被拒绝；按 **Esc** 结束动作后可成功保存。
- [ ] **待用户在 Windows 实机勾选** — 关闭 GUI 窗口后，原全局热键（如 **F12**）不再触发任何 `tools/d4` 动作。

### 游戏内验收（Windows + D4 前台）

- [ ] **待用户在 Windows 实机勾选** — 用 **F8** 校准 `grid.x_delta` / `grid.y_delta` 及 `buttons` 下四个固定按钮坐标（`chong_su`、`shan_bian`、`make_shen_hua`、`clear`）。
- [ ] **待用户在 Windows 实机勾选** — **仍装**（F9）：Ctrl+左键遍历背包，行为对齐原 `d4.lua`。
- [ ] **待用户在 Windows 实机勾选** — **卖装**（F12）：右键遍历背包。
- [ ] **待用户在 Windows 实机勾选** — **连点**（F10）：在目标 UI 连点购买。
- [ ] **待用户在 Windows 实机勾选** — **嬗变**（F6）：批量嬗变流程完整跑通。
- [ ] **待用户在 Windows 实机勾选** — **神话**（F7）：批量制作神话流程完整跑通。
