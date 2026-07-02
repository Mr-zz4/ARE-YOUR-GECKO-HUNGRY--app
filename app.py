import streamlit as st
import datetime
import os

记录文件夹 = "D:/宠物记录"
os.makedirs(记录文件夹, exist_ok=True)

def 获取文件路径(名字):
    return f"{记录文件夹}/{名字}.txt"

def 获取所有宠物():
    宠物列表 = []
    for 文件 in os.listdir(记录文件夹):
        if 文件.endswith(".txt"):
            宠物列表.append(文件.replace(".txt", ""))
    return 宠物列表

def 读取周期(名字):
    try:
        with open(获取文件路径(名字), "r", encoding="utf-8") as f:
            for 行 in f.readlines():
                if 行.startswith("喂食周期:"):
                    return int(行.replace("喂食周期:", "").strip())
    except FileNotFoundError:
        pass
    return 7

def 读取上次喂食(名字):
    try:
        with open(获取文件路径(名字), "r", encoding="utf-8") as f:
            记录 = f.readlines()
        日期记录 = [行.strip() for 行 in 记录
                   if not 行.startswith("喂食周期:") and 行.strip()]
        if 日期记录:
            return datetime.date.fromisoformat(日期记录[-1])
    except FileNotFoundError:
        pass
    return None

def 保存喂食记录(名字):
    今天 = datetime.date.today()
    with open(获取文件路径(名字), "a", encoding="utf-8") as f:
        f.write(f"{今天}\n")
    return 今天

def 新增宠物(名字, 周期):
    with open(获取文件路径(名字), "w", encoding="utf-8") as f:
        f.write(f"喂食周期:{周期}\n")

def 补录日期(名字, 日期):
    with open(获取文件路径(名字), "a", encoding="utf-8") as f:
        f.write(f"{日期}\n")

# ===== 网页界面 =====
st.title("🦎 喂了么！")

宠物列表 = 获取所有宠物()

# 侧边栏：选择宠物
with st.sidebar:
    st.header("我的宠物们")

    if 宠物列表:
        当前宠物 = st.selectbox("选择宠物", 宠物列表)
    else:
        st.warning("还没有宠物，先添加一只吧！")
        当前宠物 = None

    st.divider()
    st.subheader("➕ 新增宠物")
    新名字 = st.text_input("宠物名字")
    新周期 = st.number_input("几天喂一次", min_value=1, value=7)
    if st.button("添加"):
        if 新名字:
            新增宠物(新名字, int(新周期))
            st.success(f"✅ 已添加 {新名字}！")
            st.rerun()

# 主界面
if 当前宠物:
    周期 = 读取周期(当前宠物)
    上次喂食 = 读取上次喂食(当前宠物)
    今天 = datetime.date.today()

    st.header(f"🐾 {当前宠物} 的喂食管理")

    # 状态卡片
    if 上次喂食 is None:
        st.warning("📋 还没有喂食记录，请先记录一次！")
    else:
        间隔天数 = (今天 - 上次喂食).days
        剩余天数 = 周期 - 间隔天数

        col1, col2, col3 = st.columns(3)
        col1.metric("上次喂食", str(上次喂食))
        col2.metric("距今天数", f"{间隔天数} 天")
        col3.metric("喂食周期", f"{周期} 天")

        if 间隔天数 >= 周期:
            st.error(f"⚠️ {当前宠物} 该吃饭了！")
        else:
            st.success(f"✅ {当前宠物} 还有 {剩余天数} 天喂食，不用着急～")

    st.divider()

    # 记录今天喂食
    if st.button(f"✅ 记录今天喂了 {当前宠物}！", use_container_width=True):
        日期 = 保存喂食记录(当前宠物)
        st.success(f"已记录 {日期}，{当前宠物} 吃饱啦！")
        st.rerun()

    # 补录历史日期
    st.subheader("📅 补录历史喂食日期")
    补录 = st.date_input("选择日期", value=今天)
    if st.button("补录"):
        补录日期(当前宠物, str(补录))
        st.success(f"✅ 已补录 {补录}！")
        st.rerun()