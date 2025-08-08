from maze_env import Maze
from RL_brain import SarsaTable, QLearningTable, SarsaLambdaTable
import threading

def run_sarsa():
    env = Maze()
    env.title("SARSA")
    RL = SarsaTable(actions=list(range(env.n_actions)))
    env.after(100, lambda: update_sarsa(env, RL))
    env.mainloop()

def run_qlearning():
    env = Maze()
    env.title("Q-Learning")
    RL = QLearningTable(actions=list(range(env.n_actions)))
    env.after(100, lambda: update_qlearning(env, RL))
    env.mainloop()

def run_sarsa_lambda():
    env = Maze()
    env.title("SARSA Lambda")
    RL = SarsaLambdaTable(actions=list(range(env.n_actions)))
    env.after(100, lambda: update_sarsa_lambda(env, RL))
    env.mainloop()


def update_sarsa(env, RL):
    for episode in range(100):
        observation = env.reset()  # 重置环境，获取初始状态
        action = RL.choose_action(str(observation))  # 根据当前状态选择动作
        while True:
            env.render()  # 渲染显示环境
            observation_, reward, done = env.step(action)  # 执行动作，获取新状态、奖励和终止标志
            action_ = RL.choose_action(str(observation_))  # 根据新状态选择下一个动作
            # SARSA学习更新：使用当前状态、动作、奖励、新状态和下一个动作
            RL.learn(str(observation), action, reward, str(observation_), action_)
            env.update_q_display(RL.q_table)  # 更新界面显示的Q值
            observation, action = observation_, action_  # 更新当前状态和动作
            if done:  # 检查是否到达终止状态
                break

def update_qlearning(env, RL):
    for episode in range(100):
        observation = env.reset()
        while True:
            env.render()  # 提供环境
            action = RL.choose_action(str(observation))  # 选择运动方向
            observation_, reward, done = env.step(action)  # 获得下一步的反馈
            RL.learn(str(observation), action, reward, str(observation_))  # 更新q值
            env.update_q_display(RL.q_table)  # 每个格子里显示Q值
            observation = observation_  # 位置移动
            if done:
                break

def update_sarsa_lambda(env, RL):
    for episode in range(100):
        observation = env.reset()
        action = RL.choose_action(str(observation))
        RL.eligibility_trace *= 0
        while True:
            env.render()
            observation_, reward, done = env.step(action)
            action_ = RL.choose_action(str(observation_))
            RL.learn(str(observation), action, reward, str(observation_), action_)
            env.update_q_display(RL.q_table)  # 更新界面显示的Q值
            observation = observation_
            action = action_
            if done:
                break

if __name__ == "__main__":
    # 同时打开3个窗口
    threading.Thread(target=run_qlearning).start()
    threading.Thread(target=run_sarsa).start()
    threading.Thread(target=run_sarsa_lambda).start()


