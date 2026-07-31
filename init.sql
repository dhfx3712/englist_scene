-- 数据库初始化脚本
CREATE TABLE IF NOT EXISTS scene_word (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scene TEXT NOT NULL,
    topic TEXT NOT NULL,
    word TEXT NOT NULL,
    pos TEXT,
    explain TEXT,
    collocation TEXT,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 插入一些测试数据
INSERT INTO scene_word (scene, topic, word, pos, explain, collocation) VALUES
('校园生活', '课堂', 'deadline', 'n.', '截止日期', 'meet the ~'),
('校园生活', '课堂', 'assignment', 'n.', '作业', 'hand in an ~'),
('校园生活', '考试', 'quiz', 'n.', '小测验', 'take a ~'),
('校园生活', '考试', 'exam', 'n.', '考试', 'final ~'),
('职场', '会议', 'agenda', 'n.', '议程', 'on the ~'),
('职场', '会议', 'minutes', 'n.', '会议记录', 'take ~'),
('职场', '邮件', 'cc', 'v.', '抄送', '~ sb. in an email');
