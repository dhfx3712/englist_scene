import re
import sqlite3
from pathlib import Path

# 场景和主题映射 - 修正为与scene_word表匹配的主题名称
SCENE_TOPIC_MAP = {
    "校园学习": ["作业与学术写作", "考试与升学", "课程与学籍管理", "图书馆与学习资源"],
    "日常生活": ["租房与住宿", "购物与消费", "餐饮与社交", "交通与出行"],
    "职场工作": ["求职与招聘", "日常办公", "职业发展", "薪资与福利"],
    "科技网络": ["核心技术概念", "网络与信息安全", "智能与数字化生活"],
    "自然环境": ["气候与极端天气", "生态与生物保护", "可持续发展", "能源与资源"],
    "健康医疗": ["就医与诊疗", "心理与精神健康", "营养与日常保健", "疾病与健康风险"],
    "社会民生": ["城市化与城市发展", "人口与养老", "社会公平与公共安全", "教育公平与道德规范"],
    "经济商业": ["宏观经济与政策", "市场贸易与企业", "投资与金融市场", "个人收支与消费"],
    "文化娱乐": ["文娱影视与日常消遣", "出行观光与景点", "户外休闲与运动", "酒店住宿与出行手续"]
}

# 路径配置
db_path = Path(__file__).parent / "vocab.db"
md_path = Path(__file__).parent / "例句文档.md"

# 连接数据库
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 创建例句表
cursor.execute("""
CREATE TABLE IF NOT EXISTS example_paragraph (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scene TEXT NOT NULL,
    topic TEXT NOT NULL,
    example TEXT NOT NULL,
    create_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# 创建索引
cursor.execute("CREATE INDEX IF NOT EXISTS idx_example_scene ON example_paragraph(scene)")
cursor.execute("CREATE INDEX IF NOT EXISTS idx_example_scene_topic ON example_paragraph(scene, topic)")

# 清空现有数据
cursor.execute("DELETE FROM example_paragraph")
cursor.execute("DELETE FROM sqlite_sequence WHERE name='example_paragraph'")

# 读取文档
with open(md_path, "r", encoding="utf-8") as f:
    content = f.read()

# 解析场景标题，提取场景和主题信息
# 标题格式示例：
# # 本次复习对话：随机抽取场景：职场工作
# # 本次复习对话：随机抽取场景：校园学习（毕业升学细分）
scene_pattern = r"# 本次复习对话：随机抽取场景：([^\n（]+)(?:（([^）]+)）)?\n"
scene_matches = list(re.finditer(scene_pattern, content))

# 构建场景到段落的映射
for i, match in enumerate(scene_matches):
    scene_name = match.group(1).strip()
    topic_info = match.group(2).strip() if match.group(2) else ""
    
    start_pos = match.start()
    end_pos = scene_matches[i+1].start() if i+1 < len(scene_matches) else len(content)
    paragraph_content = content[start_pos:end_pos].strip()
    
    # 匹配场景名称
    matched_scene = None
    for s in SCENE_TOPIC_MAP.keys():
        if s in scene_name or scene_name in s:
            matched_scene = s
            break
    
    # 特殊处理：经济金融 -> 经济商业
    if not matched_scene and "经济" in scene_name:
        matched_scene = "经济商业"
    
    if not matched_scene:
        print(f"Warning: Could not match scene for: {scene_name}")
        continue
    
    # 匹配主题
    matched_topic = None
    # 从主题信息中匹配
    for t in SCENE_TOPIC_MAP[matched_scene]:
        if t in topic_info or any(keyword in topic_info for keyword in [t.split("与")[0], t.split("与")[-1]]):
            matched_topic = t
            break
    
    # 如果没有从主题信息中匹配到，尝试从段落内容中匹配
    if not matched_topic:
        for t in SCENE_TOPIC_MAP[matched_scene]:
            if t in paragraph_content or any(keyword in paragraph_content for keyword in [t.split("与")[0], t.split("与")[-1]]):
                matched_topic = t
                break
    
    # 如果还没有匹配到，使用第一个主题
    if not matched_topic:
        matched_topic = SCENE_TOPIC_MAP[matched_scene][0]
    
    # 插入数据库
    cursor.execute(
        """
        INSERT INTO example_paragraph (scene, topic, example)
        VALUES (?, ?, ?)
        """,
        (matched_scene, matched_topic, paragraph_content)
    )
    print(f"Inserted: {matched_scene} - {matched_topic}")

# 提交并关闭
conn.commit()

# 打印结果
print("\nDatabase populated successfully!")
print("Scenes with examples:", sorted(set(row[0] for row in conn.execute("SELECT DISTINCT scene FROM example_paragraph"))))
print("\nTopics by scene:")
for scene in sorted(SCENE_TOPIC_MAP.keys()):
    topics = sorted(set(row[0] for row in conn.execute("SELECT DISTINCT topic FROM example_paragraph WHERE scene=?", (scene,))))
    if topics:
        print(f"  {scene}: {topics}")
print("\nTotal examples:", conn.execute("SELECT COUNT(*) FROM example_paragraph").fetchone()[0])

conn.close()
