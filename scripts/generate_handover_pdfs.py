import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "output" / "pdf"
FONT_REGULAR = Path(r"C:\Windows\Fonts\Deng.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\Dengb.ttf")
FONT_MONO = Path(r"C:\Windows\Fonts\consola.ttf")


def register_fonts():
    pdfmetrics.registerFont(TTFont("Deng", str(FONT_REGULAR)))
    pdfmetrics.registerFont(TTFont("DengBold", str(FONT_BOLD)))
    mono = FONT_MONO if FONT_MONO.exists() else FONT_REGULAR
    pdfmetrics.registerFont(TTFont("Mono", str(mono)))


def make_styles(theme):
    styles = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "Title",
            fontName="DengBold",
            fontSize=29,
            leading=40,
            textColor=theme["dark"],
            alignment=TA_LEFT,
            spaceAfter=8,
        ),
        "subtitle": ParagraphStyle(
            "Subtitle",
            fontName="Deng",
            fontSize=11.5,
            leading=20,
            textColor=theme["muted"],
            spaceAfter=14,
        ),
        "kicker": ParagraphStyle(
            "Kicker",
            fontName="DengBold",
            fontSize=9,
            leading=14,
            textColor=theme["primary"],
            spaceAfter=10,
        ),
        "h1": ParagraphStyle(
            "H1",
            fontName="DengBold",
            fontSize=18,
            leading=25,
            textColor=theme["dark"],
            spaceBefore=12,
            spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "H2",
            fontName="DengBold",
            fontSize=12,
            leading=18,
            textColor=theme["primary"],
            spaceBefore=9,
            spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "Body",
            fontName="Deng",
            fontSize=9.4,
            leading=16,
            textColor=theme["dark"],
            spaceAfter=6,
        ),
        "small": ParagraphStyle(
            "Small",
            fontName="Deng",
            fontSize=8,
            leading=13,
            textColor=theme["muted"],
        ),
        "code": ParagraphStyle(
            "Code",
            fontName="Mono",
            fontSize=8,
            leading=13,
            textColor=theme["dark"],
            leftIndent=2,
            rightIndent=2,
        ),
        "code_cjk": ParagraphStyle(
            "CodeCJK",
            fontName="Deng",
            fontSize=8.4,
            leading=14,
            textColor=theme["dark"],
            leftIndent=2,
            rightIndent=2,
        ),
        "table_header": ParagraphStyle(
            "TableHeader",
            fontName="DengBold",
            fontSize=8,
            leading=12,
            textColor=colors.white,
        ),
        "cover_note": ParagraphStyle(
            "CoverNote",
            fontName="Deng",
            fontSize=9,
            leading=16,
            textColor=theme["muted"],
            spaceAfter=8,
        ),
    }


def paragraph(value, style):
    return Paragraph(value.replace("\n", "<br/>"), style)


def info_table(rows, styles, theme, widths=(42 * mm, 125 * mm)):
    data = [
        [
            paragraph("项目", styles["table_header"]),
            paragraph("当前值", styles["table_header"]),
        ]
    ]
    for key, value in rows:
        data.append([paragraph(key, styles["body"]), paragraph(value, styles["small"])])
    table = Table(data, colWidths=list(widths), repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), theme["primary"]),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, theme["bg"]]),
                ("BOX", (0, 0), (-1, -1), 0.65, theme["line"]),
                ("INNERGRID", (0, 0), (-1, -1), 0.3, theme["line"]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def code_box(text, styles, theme):
    code_style = styles["code_cjk"] if re.search(r"[\u4e00-\u9fff]", text) else styles["code"]
    table = Table(
        [[paragraph(text, code_style)]],
        colWidths=[167 * mm],
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), theme["code_bg"]),
                ("BOX", (0, 0), (-1, -1), 0.6, theme["line"]),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return table


def callout(title, body, styles, theme, warning=False):
    accent = theme["warning"] if warning else theme["primary"]
    table = Table(
        [[paragraph(f"<b>{title}</b><br/>{body}", styles["body"])]],
        colWidths=[167 * mm],
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), theme["bg"]),
                ("LINEBEFORE", (0, 0), (0, -1), 4, accent),
                ("BOX", (0, 0), (-1, -1), 0.35, theme["line"]),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )
    return table


def section(number, title, styles):
    return KeepTogether(
        [
            Spacer(1, 3 * mm),
            paragraph(f"{number} / {title}", styles["h1"]),
        ]
    )


def build_pdf(filename, document_title, short_title, theme, story_builder):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output = OUTPUT_DIR / filename
    styles = make_styles(theme)

    def page(canvas, document):
        page_no = canvas.getPageNumber()
        canvas.saveState()
        canvas.setFillColor(theme["primary"])
        canvas.rect(0, A4[1] - 7 * mm, A4[0], 7 * mm, fill=1, stroke=0)
        canvas.setFillColor(theme["muted"])
        canvas.setFont("Deng", 7.5)
        canvas.drawString(21 * mm, 10 * mm, short_title)
        canvas.drawRightString(A4[0] - 21 * mm, 10 * mm, f"第 {page_no} 页")
        if page_no > 1:
            canvas.setStrokeColor(theme["line"])
            canvas.setLineWidth(0.4)
            canvas.line(21 * mm, A4[1] - 13 * mm, A4[0] - 21 * mm, A4[1] - 13 * mm)
        canvas.restoreState()

    doc = BaseDocTemplate(
        str(output),
        pagesize=A4,
        rightMargin=21 * mm,
        leftMargin=21 * mm,
        topMargin=23 * mm,
        bottomMargin=20 * mm,
        title=document_title,
        author="Codex",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=page)])
    doc.build(story_builder(styles, theme))
    print(output)


def website_story(styles, theme):
    story = [
        Spacer(1, 18 * mm),
        paragraph("MEDICAL BLANKET MONITOR / HANDOVER", styles["kicker"]),
        paragraph("网站服务器<br/>部署与运维交接", styles["title"]),
        paragraph(
            "适用于当前局域网演示环境、生产迁移、日常发布、故障处理和回滚。"
            "本文档不包含服务器密码或私钥。",
            styles["subtitle"],
        ),
        Spacer(1, 8 * mm),
        info_table(
            [
                ("网站入口", "http://172.20.10.12/"),
                ("服务器地址", "172.20.10.12"),
                ("SSH 用户", "h"),
                ("MQTT TCP", "mqtt://172.20.10.12:1883"),
                ("MQTT WebSocket", "ws://172.20.10.12:8083/mqtt"),
                ("健康接口", "http://172.20.10.12/api/health"),
                ("生成日期", "2026-11-07"),
            ],
            styles,
            theme,
        ),
        Spacer(1, 15 * mm),
        paragraph(
            "交付原则：Java 后端负责业务、权限和状态调度；EMQX 负责消息；"
            "MediaMTX 负责视频；Nginx 统一入口。视频流不经过 Java 服务。",
            styles["cover_note"],
        ),
        PageBreak(),
        section("01", "系统组成", styles),
        paragraph(
            "平台由 Vue 3 前端、Spring Boot 后端、EMQX、MediaMTX 和 Nginx 组成。"
            "服务器只保存业务数据、设备地址和状态，不承担视频转码。",
            styles["body"],
        ),
        info_table(
            [
                ("前端", "Vue 3 + Vite + TypeScript + Element Plus"),
                ("后端", "Spring Boot 4.x / Java 17"),
                ("消息代理", "EMQX 5.8"),
                ("视频节点", "Jetson MediaMTX"),
                ("入口网关", "Nginx 1.18"),
                ("Web 目录", "/var/www/blanket"),
                ("后端 JAR", "/opt/blanket/blanket-backend.jar"),
            ],
            styles,
            theme,
        ),
        Spacer(1, 5 * mm),
        section("02", "核心数据流", styles),
        info_table(
            [
                ("传感器", "设备主动发布 MQTT 数据到 EMQX"),
                ("平台后端", "订阅 MQTT，保存最新状态并通过 WebSocket 推送"),
                ("摄像头", "摄像头主动推送 RTMP 到 MediaMTX"),
                ("浏览器视频", "浏览器直接拉取 WebRTC 或 HLS"),
                ("视频备用", "WebRTC 实时优先，HLS 作为兼容回退"),
            ],
            styles,
            theme,
        ),
        callout(
            "关键边界",
            "平台服务器不主动拉取摄像头视频。若视频异常，应优先检查摄像头网络、"
            "MediaMTX 和浏览器到摄像头的端口，而不是 Java 后端。",
            styles,
            theme,
        ),
        PageBreak(),
        section("03", "一键部署", styles),
        paragraph("在项目根目录执行以下命令：", styles["body"]),
        code_box(
            ".\\deploy-server.cmd\n\n"
            "# 只发布已经构建好的文件\n"
            ".\\deploy-server.cmd -SkipBuild\n\n"
            "# 部署到另一台服务器\n"
            ".\\deploy-server.cmd -ServerHost 新服务器IP -ServerUser h",
            styles,
            theme,
        ),
        Spacer(1, 4 * mm),
        paragraph("脚本自动完成：", styles["h2"]),
        paragraph(
            "TypeScript 检查 -> Vite 构建 -> 后端测试和打包 -> 压缩上传 -> "
            "服务器备份 -> 替换静态文件和 JAR -> 重启后端 -> Nginx 校验 -> "
            "健康检查 -> 失败自动回滚。",
            styles["body"],
        ),
        callout(
            "网络重试",
            "发布脚本会对上传和远端执行自动重试，避免热点或局域网短暂抖动导致一次失败。",
            styles,
            theme,
        ),
        section("04", "主要服务与目录", styles),
        code_box(
            "systemctl status nginx\n"
            "systemctl status blanket-backend\n"
            "systemctl status blanket-system-time\n\n"
            "journalctl -u blanket-backend -f\n"
            "tail -f /var/log/nginx/error.log",
            styles,
            theme,
        ),
        Spacer(1, 4 * mm),
        info_table(
            [
                ("网站文件", "/var/www/blanket"),
                ("后端服务", "blanket-backend.service"),
                ("MQTT 校时", "blanket-system-time.service"),
                ("网站备份", "/var/backups/blanket/website-*.tar.gz"),
                ("后端备份", "/var/backups/blanket/backend-*.jar"),
            ],
            styles,
            theme,
        ),
        PageBreak(),
        section("05", "健康检查与常用接口", styles),
        code_box(
            "curl -I http://172.20.10.12/\n"
            "curl -s http://172.20.10.12/api/health\n"
            "ss -ltn | grep -E ':(80|1883|8080|8083|18083) '",
            styles,
            theme,
        ),
        Spacer(1, 4 * mm),
        info_table(
            [
                ("健康检查", "/api/health"),
                ("服务器时间", "/api/public/time"),
                ("全部传感器", "/api/public/sensors"),
                ("单床数据", "/api/public/sensors/{bedId}"),
                ("单床十六进制", "/api/public/sensors/{bedId}/hex"),
                ("告警列表", "/api/public/alarms"),
                ("告警 WebSocket", "ws://172.20.10.12/ws/alarms"),
            ],
            styles,
            theme,
        ),
        callout(
            "正常结果",
            "健康接口必须返回 status=UP 和 mqttConnected=true。"
            "若为 false，先检查 EMQX 监听 1883 和后端环境配置。",
            styles,
            theme,
        ),
        PageBreak(),
        section("06", "故障排查", styles),
        paragraph("<b>网站打不开</b><br/>依次检查 80 端口、Nginx、首页文件和静态入口。最新版本首页应引用当前 Vite 构建的主 JS。", styles["body"]),
        paragraph("<b>首页空白</b><br/>通常是旧首页指向了不存在的 JS。重新执行 deploy-server.cmd，并强制刷新浏览器缓存。", styles["body"]),
        paragraph("<b>登录成功但接口失败</b><br/>检查 /api/ 转发、后端 8080 和 Nginx 配置片段。", styles["body"]),
        paragraph("<b>传感器数据不更新</b><br/>检查 MQTT 账号 ACL、Topic、EMQX 连接、Java 日志和 WebSocket。", styles["body"]),
        paragraph("<b>视频无画面</b><br/>先测试摄像头 8888 和 8889 端口，再看 MediaMTX 与浏览器控制台。Java 后端不是视频转发节点。", styles["body"]),
        callout(
            "不要使用旧 IP",
            "当前网站地址为 172.20.10.12，摄像头为 172.20.10.10。"
            "IP 改变后需要更新服务器部署参数和摄像头默认节点。",
            styles,
            theme,
            warning=True,
        ),
        PageBreak(),
        section("07", "回滚与安全", styles),
        paragraph("自动发布失败时，服务器会恢复发布前备份。人工恢复网站：", styles["body"]),
        code_box(
            "sudo tar -C /var/www/blanket -xzf /var/backups/blanket/website-时间.tar.gz\n"
            "sudo chown -R www-data:www-data /var/www/blanket\n"
            "sudo nginx -t\n"
            "sudo systemctl reload nginx",
            styles,
            theme,
        ),
        Spacer(1, 4 * mm),
        paragraph("人工恢复后端：", styles["body"]),
        code_box(
            "sudo install -o www-data -g www-data -m 644 \\\n"
            "  /var/backups/blanket/backend-时间.jar \\\n"
            "  /opt/blanket/blanket-backend.jar\n"
            "sudo systemctl restart blanket-backend",
            styles,
            theme,
        ),
        callout(
            "生产上线前",
            "启用 HTTPS；修改全部演示密码；限制 22、3306、18083 的访问来源；"
            "为每张床位分配独立 MQTT 账号；建立数据库和业务数据备份。",
            styles,
            theme,
            warning=True,
        ),
        section("08", "交接确认清单", styles),
        info_table(
            [
                ("网站访问", "HTTP 200，登录页可显示"),
                ("账号登录", "管理员和护士账号可进入总览"),
                ("后端健康", "UP，MQTT connected=true"),
                ("一键部署", "deploy-server.cmd 可执行"),
                ("回滚路径", "/var/backups/blanket 可读取"),
                ("凭据管理", "密码与私钥仅保存在本地 private 目录"),
            ],
            styles,
            theme,
        ),
    ]
    return story


def camera_story(styles, theme):
    story = [
        Spacer(1, 18 * mm),
        paragraph("JETSON CAMERA / HANDOVER", styles["kicker"]),
        paragraph("摄像头节点<br/>部署与运维交接", styles["title"]),
        paragraph(
            "适用于 Jetson Nano、IMX219、MediaMTX 实时视频、内存维护、"
            "录像启停、故障排查和一键发布。",
            styles["subtitle"],
        ),
        Spacer(1, 8 * mm),
        info_table(
            [
                ("摄像头地址", "172.20.10.10"),
                ("SSH 用户", "lg"),
                ("推流服务", "camera-stream.service"),
                ("媒体路径", "camera-01"),
                ("HLS", "http://172.20.10.10:8888/camera-01/index.m3u8"),
                ("WebRTC", "http://172.20.10.10:8889/camera-01"),
                ("当前录像", "暂停新录像"),
                ("内存策略", "至少保留 50% 可用内存"),
                ("生成日期", "2026-11-07"),
            ],
            styles,
            theme,
        ),
        Spacer(1, 12 * mm),
        paragraph(
            "当前画质为 640x360、10fps、300kbps，优先保证热点网络下的连续性和实时性。",
            styles["cover_note"],
        ),
        PageBreak(),
        section("01", "硬件与服务", styles),
        info_table(
            [
                ("设备", "Jetson Nano"),
                ("摄像头", "IMX219"),
                ("编码", "NVIDIA H.264 / GStreamer"),
                ("流媒体", "MediaMTX Docker 容器"),
                ("RTMP 推流", "rtmp://127.0.0.1:1935/camera-01"),
                ("RTSP 本地", "rtsp://127.0.0.1:8554/camera-01"),
                ("录像目录", "/var/lib/mediamtx/recordings"),
            ],
            styles,
            theme,
        ),
        section("02", "视频链路", styles),
        info_table(
            [
                ("采集", "IMX219 -> GStreamer"),
                ("编码和推流", "H.264 -> RTMP"),
                ("媒体节点", "MediaMTX"),
                ("浏览器实时", "WebRTC 优先"),
                ("浏览器兼容", "lowLatency HLS 备用"),
                ("平台关系", "Java 平台只保存地址和状态"),
            ],
            styles,
            theme,
        ),
        callout(
            "实时画面说明",
            "WebRTC 是实时线路。HLS 是兼容回退，允许少量延迟。"
            "播放器已改为仅请求视频轨道，避免音频轨道造成连接成功但无帧。",
            styles,
            theme,
        ),
        PageBreak(),
        section("03", "一键部署", styles),
        code_box(
            ".\\deploy-camera.cmd\n\n"
            "# 指定另一台摄像头\n"
            ".\\deploy-camera.cmd -ServerHost 新摄像头IP -ServerUser lg\n\n"
            "# 同时指定医用平台服务器\n"
            ".\\deploy-camera.cmd -ServerHost 新摄像头IP -PlatformServerHost 平台IP",
            styles,
            theme,
        ),
        Spacer(1, 4 * mm),
        paragraph(
            "发布器会备份配置、安装 GStreamer 和 MediaMTX 服务、保持录像开关、"
            "更新内存维护策略、重启服务并执行 RTSP 健康检查。失败时自动回滚。",
            styles["body"],
        ),
        callout(
            "SSH 信任",
            "部署使用项目专用密钥和 blanket_known_hosts，不关闭 SSH 主机校验。"
            "服务器 IP 变化时应使用新的部署参数，而不是复用错误的主机指纹。",
            styles,
            theme,
        ),
        section("04", "setvdserver 的准确含义", styles),
        paragraph(
            "该命令只设置医用平台服务器地址，不修改视频推流节点，也不接收 "
            "--media-host 参数。",
            styles["body"],
        ),
        code_box(
            "sudo setvdserver 172.20.10.12\n"
            "sudo setvdserver --show\n\n"
            "# 结果示例\n"
            "医用平台：http://172.20.10.12:80\n"
            "视频推流：rtmp://127.0.0.1:1935/camera-01",
            styles,
            theme,
        ),
        PageBreak(),
        section("05", "录像开关", styles),
        paragraph("当前处于暂停新录像状态。实时画面不受影响，已有录像默认保留。", styles["body"]),
        code_box(
            "sudo blanket-camera-recording status\n"
            "sudo blanket-camera-recording off\n"
            "sudo blanket-camera-recording on",
            styles,
            theme,
        ),
        Spacer(1, 4 * mm),
        info_table(
            [
                ("状态文件", "/etc/blanket/camera-recording.env"),
                ("MediaMTX 配置", "/opt/mediamtx/mediamtx.yml"),
                ("当前 RECORDING_ENABLED", "false"),
                ("当前 MediaMTX record", "false"),
            ],
            styles,
            theme,
        ),
        callout(
            "恢复录像",
            "执行 blanket-camera-recording on 后，动态保留策略会重新生效。"
            "恢复前应确认剩余磁盘空间。",
            styles,
            theme,
        ),
        section("06", "内存与存储维护", styles),
        info_table(
            [
                ("维护定时器", "blanket-camera-maintenance.timer"),
                ("执行频率", "每 5 分钟"),
                ("内存目标", "可用内存至少 50%"),
                ("内存动作", "低于目标时清理页缓存，不终止推流"),
                ("日志上限", "约 100MB"),
                ("磁盘预留", "约 15%"),
                ("录像上限", "动态保留，最长 24 小时"),
            ],
            styles,
            theme,
        ),
        paragraph(
            "记录当前动态保留结果的文件：/var/lib/blanket-camera/retention-status",
            styles["body"],
        ),
        PageBreak(),
        section("07", "常用运维命令", styles),
        code_box(
            "systemctl status camera-stream.service\n"
            "journalctl -u camera-stream.service -f\n"
            "sudo docker logs -f mediamtx\n"
            "sudo docker restart mediamtx\n"
            "sudo systemctl restart camera-stream.service\n\n"
            "/usr/local/bin/blanket-camera-healthcheck camera-01\n"
            "sudo blanket-camera-recording status",
            styles,
            theme,
        ),
        section("08", "无画面排查顺序", styles),
        paragraph("<b>1. 检查摄像头网络</b><br/>Win+R 打开 PowerShell，执行 ping 172.20.10.10。", styles["body"]),
        paragraph("<b>2. 检查端口</b><br/>WebRTC 使用 8889，HLS 使用 8888，回放使用 9996。", styles["body"]),
        paragraph("<b>3. 检查推流进程</b><br/>camera-stream.service 必须为 active，RTSP 健康检查必须通过。", styles["body"]),
        paragraph("<b>4. 检查浏览器</b><br/>先强制刷新，再查看视频区域右下角显示的线路名称。", styles["body"]),
        paragraph("<b>5. 检查 MediaMTX</b><br/>若 WebRTC 无帧，确认 UDP 8189 可达；HLS 请求必须带 cookieCheck=1。", styles["body"]),
        PageBreak(),
        section("09", "回滚与备份", styles),
        code_box(
            "ls -lt /var/backups/blanket-camera\n\n"
            "# 发布脚本失败时会自动恢复最近一次备份\n"
            "# 人工恢复由运维人员按备份内容执行",
            styles,
            theme,
        ),
        callout(
            "禁止操作",
            "不要在录制进行中直接删除当前 MP4 文件；不要用 rm -rf 删除整个录像目录；"
            "不要把私钥、密码提交到 GitHub。",
            styles,
            theme,
            warning=True,
        ),
        section("10", "交接确认清单", styles),
        info_table(
            [
                ("SSH", "专用部署密钥可登录"),
                ("一键部署", "deploy-camera.cmd 可执行"),
                ("实时流", "RTSP 健康检查和 WebRTC 可出帧"),
                ("平台地址", "setvdserver --show 显示正确"),
                ("录像", "当前为关闭状态"),
                ("内存", "可用内存维持在 50% 左右或以上"),
                ("备份", "/var/backups/blanket-camera 已生成"),
            ],
            styles,
            theme,
        ),
    ]
    return story


def main():
    register_fonts()
    website_theme = {
        "primary": colors.HexColor("#1E6F5C"),
        "dark": colors.HexColor("#173B36"),
        "muted": colors.HexColor("#637B75"),
        "bg": colors.HexColor("#F2F8F5"),
        "line": colors.HexColor("#D5E5DF"),
        "code_bg": colors.HexColor("#EAF3EF"),
        "warning": colors.HexColor("#B94D3B"),
    }
    camera_theme = {
        "primary": colors.HexColor("#1D6573"),
        "dark": colors.HexColor("#183A42"),
        "muted": colors.HexColor("#64787E"),
        "bg": colors.HexColor("#EFF8F9"),
        "line": colors.HexColor("#D2E4E7"),
        "code_bg": colors.HexColor("#E6F2F4"),
        "warning": colors.HexColor("#B85C38"),
    }
    build_pdf(
        "medical-blanket-website-handover.pdf",
        "医用智能毯平台网站服务器部署与运维交接",
        "医用智能毯平台 / 网站服务器交接",
        website_theme,
        website_story,
    )
    build_pdf(
        "medical-blanket-camera-handover.pdf",
        "医用智能毯平台摄像头节点部署与运维交接",
        "医用智能毯平台 / 摄像头节点交接",
        camera_theme,
        camera_story,
    )


if __name__ == "__main__":
    main()
