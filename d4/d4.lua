--基础知识
-- 1	鼠标左键
-- 2	鼠标右键
-- 3	鼠标中键
-- 4	鼠标按键 M1 一般第一个侧键
-- 5	鼠标按键 M2 一般第二个侧键
--有的高级鼠标可能有更多侧键请自行往后尝试678等按键值
-- 0表示暂时不设置
-- 调整技能顺序或增删技能：只改下方 SKILL_KEY_SEQUENCE、SKILL_KEY_SEQUENCE_SHIFT

-- 按键间隔定义 都是毫秒 一般也不用动
local KEY_INTERVAL_MS = 50
-- 释放等待轮询间隔 
local RELEASE_WAIT_POLL_MS = 50
local SHIFT_KEY = "lshift"
local CTRL_KEY = "lctrl"



-- 以下开始根据情况自己改
-- 1.仍装备触发按键 仍装备请将鼠标放在背包第一个格子正中心然后触发执行
local dropItemsKey = -1
--x_delta是装备格子的正中心的横向距离的差值
--y_delta是装备格子的正中心的纵向距离的差值，
--如果仍装备执行偏离了 手动调整
--1900 5000是27寸显示器全屏模式下的值。作为参考值。
local x_delta = 1900
local y_delta = 5000

-- 2.卖装备触发按键 卖装备请将鼠标放在背包第一个格子正中心然后触发执行
local sellItemsKey = 4  

-- 3.连按鼠标右键 一般用来连续购买装备 鼠标放在需要购买的物品栏上
local buyItemsKey = 5

-- 4.技能宏触发按键 按下执行，再按一次取消执行
local skillsKey = -1
-- 技能组定义第一组：常规按键，按顺序施放
local SKILL_KEY_SEQUENCE = { "1", "2", "3", "4"}
-- 第二组：需按住 shift 再按（如与鼠标键冲突的技能栏）
local SKILL_KEY_SEQUENCE_SHIFT = { "5", "6" }
-- 技能轮询间隔 比如放完一整轮技能，下一次再按的间隔 自己看情况微调
local CYCLE_GAP_MS = 3000

loopActive =false
loopTimer = nil



function OnEvent(event, arg)
    if (event == "MOUSE_BUTTON_PRESSED" and arg == dropItemsKey) then
        -- d4仍装备
        local x, y = GetMousePosition()
        PressKey(CTRL_KEY)
        for a = 0, 2 do
          for b = 0, 10 do 
            MoveMouseTo(x + b * x_delta, y + a * y_delta)
            Sleep(KEY_INTERVAL_MS)
            PressAndReleaseMouseButton(1)
            Sleep(KEY_INTERVAL_MS)
          end
        end
       ReleaseKey(CTRL_KEY)
    end
    if (event == "MOUSE_BUTTON_PRESSED" and arg == buyItemsKey) then
        -- 一直按右键 赌装备用 连按33次
        local x, y = GetMousePosition()
        for a = 0, 32 do
          Sleep(KEY_INTERVAL_MS)
          PressAndReleaseMouseButton(3)
          Sleep(KEY_INTERVAL_MS)
        end
    end
    if (event == "MOUSE_BUTTON_PRESSED" and arg == sellItemsKey) then
         -- d4卖装备
        local x, y = GetMousePosition()
        for a = 0, 2 do
          for b = 0, 10 do 
            MoveMouseTo(x + b * x_delta, y + a * y_delta)
            Sleep(KEY_INTERVAL_MS)
            PressAndReleaseMouseButton(3)
            Sleep(KEY_INTERVAL_MS)

          end
        end
    end
    
end
