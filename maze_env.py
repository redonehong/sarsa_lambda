
import numpy as np
import time
import sys

if sys.version_info.major == 2:
    import Tkinter as tk
else:
    import tkinter as tk


UNIT = 120   # 显示大小
MAZE_H = 5  # 格子数高
MAZE_W = 6  # 格子数宽


class Maze(tk.Tk, object):
    def __init__(self):
        super(Maze, self).__init__()
        self.action_space = ['u', 'd', 'l', 'r']   # 定义空间动作：上下左右
        self.n_actions = len(self.action_space)  # 动作的维度，4个动作
        self.title('maze')
        self.geometry('{0}x{1}'.format(MAZE_W * UNIT, MAZE_H * UNIT))  #  窗口的大小
        self._build_maze()   #  初始化这个窗口

    #  初始化创建图像格子和上面的东西
    def _build_maze(self):
        self.canvas = tk.Canvas(self, bg='white',   #  画这个窗口
                           height=MAZE_H * UNIT,
                           width=MAZE_W * UNIT)

        # 画格子
        for c in range(0, MAZE_W * UNIT, UNIT):
            x0, y0, x1, y1 = c, 0, c, MAZE_H * UNIT
            self.canvas.create_line(x0, y0, x1, y1)
        for r in range(0, MAZE_H * UNIT, UNIT):
            x0, y0, x1, y1 = 0, r, MAZE_W * UNIT, r
            self.canvas.create_line(x0, y0, x1, y1)

        # 原始点位位置
        origin = np.array([60, 60])

        # 黑洞1画一个黑色方块
        hell1_center = origin + np.array([UNIT * 2, UNIT])
        self.hell1 = self.canvas.create_rectangle(
            hell1_center[0] - 55, hell1_center[1] - 55,
            hell1_center[0] + 55, hell1_center[1] + 55,
            fill='#999999')
        # 黑洞2画一个黑色方块
        hell2_center = origin + np.array([UNIT, UNIT * 2])
        self.hell2 = self.canvas.create_rectangle(
            hell2_center[0] - 55, hell2_center[1] - 55,
            hell2_center[0] + 55, hell2_center[1] + 55,
            fill='#999999')
        # 黑洞3画一个黑色方块
        hell3_center = origin + np.array([UNIT * 3, UNIT * 2])
        self.hell3 = self.canvas.create_rectangle(
            hell3_center[0] - 55, hell3_center[1] - 55,
            hell3_center[0] + 55, hell3_center[1] + 55,
            fill='#999999')
        # 黑洞4画一个黑色方块
        hell4_center = origin + np.array([UNIT , UNIT * 3])
        self.hell4 = self.canvas.create_rectangle(
            hell4_center[0] - 55, hell4_center[1] - 55,
            hell4_center[0] + 55, hell4_center[1] + 55,
            fill='#999999')

        # 终点画一个园
        oval_center = origin + UNIT * 2
        self.oval = self.canvas.create_oval(
            oval_center[0] - 55, oval_center[1] - 55,
            oval_center[0] + 55, oval_center[1] + 55,
            fill='yellow')

        # 机器人画一个红色方块,他的名字叫rect
        self.rect = self.canvas.create_rectangle(
            origin[0] - 55, origin[1] - 55,
            origin[0] + 55, origin[1] + 55,
            fill='red',
            stipple="gray25")

        # 创建四个方向的Q值标签（上、下、右、左）
        self.q_labels = {}  # 格式: {(x,y,direction): text_id}
        self.eligibility_trace ={}
        for x in range(MAZE_W):
            for y in range(MAZE_H):
                # 上 (0)
                self.q_labels[(x, y, 0)] = self.canvas.create_text(
                    x * UNIT + UNIT // 2, y * UNIT + UNIT // 4,
                    text="", font=('Arial', 10), fill='black'
                )
                # 下 (1)
                self.q_labels[(x, y, 1)] = self.canvas.create_text(
                    x * UNIT + UNIT // 2, y * UNIT + 3 * UNIT // 4,
                    text="", font=('Arial', 10), fill='black'
                )
                # 右 (2)
                self.q_labels[(x, y, 2)] = self.canvas.create_text(
                    x * UNIT + 3 * UNIT // 4, y * UNIT + UNIT // 2,
                    text="", font=('Arial', 10), fill='black'
                )
                # 左 (3)
                self.q_labels[(x, y, 3)] = self.canvas.create_text(
                    x * UNIT + UNIT // 4, y * UNIT + UNIT // 2,
                    text="", font=('Arial', 10), fill='black'
                )

        # pack all
        self.canvas.pack()  # 简单自动排列，适合快速布局

    def update_q_display(self, q_table):
        """在四个方向分别显示对应Q值"""
        for (x,y,direction), label in self.q_labels.items():
            state = str([
                x*UNIT + 5.0, y*UNIT + 5.0,
                (x+1)*UNIT -5.0, (y+1)*UNIT -5.0
            ])
            if state in q_table.index:
                q_value = q_table.loc[state][direction]
                self.canvas.itemconfig(label, text=f"{q_value:.3f}")
            else:
                self.canvas.itemconfig(label, text="")


    # 重画机器人的位置
    def reset(self):
        self.update()
        time.sleep(0.5)
        self.canvas.delete(self.rect)
        origin = np.array([60, 60])
        self.rect = self.canvas.create_rectangle(
            origin[0] - 55, origin[1] - 55,
            origin[0] + 55, origin[1] + 55,
            fill='red',
            stipple="gray25"
            )
        return self.canvas.coords(self.rect) # 返回当前红色矩形（self.rect）的四角坐标

    #
    def step(self, action):
        s = self.canvas.coords(self.rect)
        # print("机器人四角坐标")
        # print(s)
        base_action = np.array([0, 0])
        # print("base_action四角坐标")

        if action == 0:   # 往上走，y值变成-1个单位
            if s[1] > UNIT:
                base_action[1] -= UNIT
                # print("上")
        elif action == 1:   # 往下走，y值变成+1个单位
            if s[1] < (MAZE_H - 1) * UNIT:
                base_action[1] += UNIT
                # print("下")
        elif action == 2:   # 向右走，x值变成+1个单位
            if s[0] < (MAZE_W - 1) * UNIT:
                base_action[0] += UNIT
                # print("右")
        elif action == 3:   # 向左走，x值变成-1个单位
            if s[0] > UNIT:
                base_action[0] -= UNIT
                # print("左")
        # print(base_action)

        self.canvas.move(self.rect, base_action[0], base_action[1])  # 根据移动方向的数据调整机器人的坐标

        s_ = self.canvas.coords(self.rect)  # 获取机器人的坐标

        # 如果机器人到达终点
        if s_ == self.canvas.coords(self.oval):
            reward = 1
            done = True
            s_ = 'terminal'
        # 如果机器人到达黑洞
        elif s_ in [self.canvas.coords(self.hell1), self.canvas.coords(self.hell2), self.canvas.coords(self.hell3), self.canvas.coords(self.hell4)]:
            self.render()  # 确保最后一步画面更新
            reward = -1
            done = True
            s_ = 'terminal'
        #  机器人在白格子里
        else:
            reward = 0
            done = False
        return s_, reward, done

    #  执行函数
    def render(self):
        time.sleep(0.1)
        self.update()

def update():
    for t in range(20):          # 运行20次试验（episodes）
        s = env.reset()          # 重置环境，获取初始状态（s）
        while True:             # 开始一个episode训练周期
            env.render()         # 渲染环境（显示图形界面）
            a = 1                # 固定执行动作1（例如 'd' 向下）
            s, r, done = env.step(a)  # 执行动作，获取新状态、奖励、是否结束
            if done:             # 如果episode结束（如到达目标或碰撞）
                break            # 跳出当前episode循环

if __name__ == '__main__':
    env = Maze()
    env.after(100, update)
    env.mainloop()