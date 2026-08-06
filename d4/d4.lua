--基础知识
-- 1	鼠标左键
-- 2	鼠标右键
-- 3	鼠标中键
-- 4	鼠标按键 M1 一般第一个侧键
-- 5	鼠标按键 M2 一般第二个侧键
--有的高级鼠标可能有更多侧键请自行往后尝试678等按键值
-- 0表示暂时不设置

--基础按键定义
local SHIFT_KEY = "lshift"
local CTRL_KEY = "lctrl"


-- 按键间隔定义 都是毫秒 一般不用动
local KEY_INTERVAL_MS = 50
-- 事件循环间隔
local LOOP_INTERVAL_MS = 800
-- 释放等待轮询间隔
local RELEASE_WAIT_POLL_MS = 50



--x_delta是背包格子的正中心的横向距离的差值
--y_delta是背包格子的正中心的纵向距离的差值，
--如果执行偏离了 手动调整
--1900 5000是27寸显示器全屏模式下的值。作为参考值。
local x_delta = 1900
local y_delta = 5000

-- 重塑按钮的坐标
local x_chongSu = 0
local y_chongSu = 0
-- 嬗变按钮的坐标
local x_shanBian = 0
local y_shanBian = 0
-- 制作神话按钮的坐标
local x_makeShenHua = 0
local y_makeShenHua = 0
-- 清除按钮的坐标
local x_clear = 0
local y_clear = 0



-- 以下开始根据情况自己改
-- 0.获取当前鼠标位置的按键
local getMousePosKey = 3
-- 1.仍装备触发按键 仍装备请将鼠标放在背包第一个格子正中心然后触发执行
local dropItemsKey = 0
-- 2.卖装备触发按键 卖装备请将鼠标放在背包第一个格子正中心然后触发执行
local sellItemsKey = 4
-- 3.连按鼠标右键 一般用来连续购买装备 鼠标放在需要购买的物品栏上
local buyItemsKey = 5
-- 4.批量嬗变
local shanBianKey = 0
-- 5.批量制作神话
local makeShenHuaKey = 0





function OnEvent(event, arg)
    if(event == "MOUSE_BUTTON_PRESSED" and arg == getMousePosKey) then
        local x, y = GetMousePosition()
        OutputLogMessage("当前鼠标位置坐标: %d, %d\n", x, y)
    end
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
    if (event == "MOUSE_BUTTON_PRESSED" and arg == shanBianKey) then
         -- d4嬗变
        local x, y = GetMousePosition()
        for a = 0, 2 do
          for b = 0, 10 do
            MoveMouseTo(x + b * x_delta, y + a * y_delta)
            Sleep(KEY_INTERVAL_MS)
            PressAndReleaseMouseButton(3)
            Sleep(KEY_INTERVAL_MS)
            -- 移动到嬗变按钮左击
            MoveMouseTo(x_shanBian,y_shanBian)
            Sleep(KEY_INTERVAL_MS)
            PressAndReleaseMouseButton(1)
            Sleep(KEY_INTERVAL_MS)
            -- 移动到重塑按钮左击
            MoveMouseTo(x_chongSu,y_chongSu)
            Sleep(KEY_INTERVAL_MS)
            PressAndReleaseMouseButton(1)
            Sleep(KEY_INTERVAL_MS)
            --点击清除按钮
            MoveMouseTo(x_clear,y_clear)
            Sleep(KEY_INTERVAL_MS)
            PressAndReleaseMouseButton(1)
            Sleep(LOOP_INTERVAL_MS)
          end
        end
    end
    if (event == "MOUSE_BUTTON_PRESSED" and arg == makeShenHuaKey) then
         -- d4批量制作神话
        local x, y = GetMousePosition()
        for a = 0, 2 do
          for b = 0, 10 do
            MoveMouseTo(x + b * x_delta, y + a * y_delta)
            Sleep(KEY_INTERVAL_MS)
            PressAndReleaseMouseButton(3)
            Sleep(KEY_INTERVAL_MS)
            -- 移动到制作神话按钮左击
            MoveMouseTo(x_makeShenHua,y_makeShenHua)
            Sleep(KEY_INTERVAL_MS)
            PressAndReleaseMouseButton(1)
            Sleep(KEY_INTERVAL_MS)
            -- 移动到重塑按钮左击
            MoveMouseTo(x_chongSu,y_chongSu)
            Sleep(KEY_INTERVAL_MS)
            PressAndReleaseMouseButton(1)
            Sleep(KEY_INTERVAL_MS)
            --点击清除按钮
            MoveMouseTo(x_clear,y_clear)
            Sleep(KEY_INTERVAL_MS)
            PressAndReleaseMouseButton(1)
            Sleep(LOOP_INTERVAL_MS)
          end
        end
    end
    
end
