import sys
import random
from datetime import datetime
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

# ================= STYLE =================
STYLE = """
QMainWindow { background-color: #0f172a; }
QTabBar::tab {
    background: #1e293b; color: #94a3b8;
    padding: 10px; border-radius: 8px; margin: 4px;
}
QTabBar::tab:selected { background: #3b82f6; color: white; }
QPushButton {
    background-color: #3b82f6; color: white;
    padding: 6px 12px; border-radius: 8px;
}
QPushButton:hover { background-color: #2563eb; }
QComboBox, QTextEdit {
    background-color: #1e293b; color: white;
    border-radius: 6px; padding: 4px;
}
QLabel { color: white; }
"""

# ================= DATA =================
class Message:
    counter = 0
    def __init__(self, sender, receiver, content, mtype):
        Message.counter += 1
        self.id = Message.counter
        self.sender = sender
        self.receiver = receiver
        self.content = content
        self.type = mtype
        self.time = datetime.now().strftime("%H:%M:%S")
        self.latency = random.randint(100, 400)

# ================= NODE =================
class NodeItem(QGraphicsEllipseItem):
    def __init__(self, x, y, label, color):
        super().__init__(0, 0, 70, 70)
        self.setPos(x, y)
        self.setBrush(QBrush(QColor("#1e293b")))
        self.setPen(QPen(QColor(color), 3))
        text = QGraphicsTextItem(label, self)
        text.setDefaultTextColor(Qt.white)
        text.setPos(10, 25)

# ================= PACKET =================
class AnimatedPacket(QGraphicsEllipseItem):
    def __init__(self, start, end, scene, label, color, on_finish=None):
        super().__init__(0, 0, 20, 20)

        self.setBrush(QBrush(QColor(color)))
        self.setZValue(2)

        self.text = QGraphicsTextItem(label, self)
        self.text.setDefaultTextColor(Qt.white)
        self.text.setScale(0.7)
        self.text.setPos(3, 2)

        self.start = start
        self.end = end
        self.progress = 0
        self.on_finish = on_finish

        self.setPos(start)

        self.timer = QTimer()
        self.timer.timeout.connect(self.animate)
        self.timer.start(16)

        scene.addItem(self)

    def animate(self):
        self.progress += 0.03
        if self.progress >= 1:
            self.timer.stop()

            if self.on_finish:
                self.on_finish()

            if self.scene():
                self.scene().removeItem(self)
            return

        x = self.start.x() + (self.end.x() - self.start.x()) * self.progress
        y = self.start.y() + (self.end.y() - self.start.y()) * self.progress
        self.setPos(x, y)

# ================= REQUEST RESPONSE =================
class RequestResponseTab(QWidget):
    def __init__(self):
        super().__init__()

        self.req = 0
        self.res = 0
        self.total_latency = 0
        self.packets = []

        layout = QVBoxLayout(self)

        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)
        layout.addWidget(self.view)

        self.pos = {
            "Client-A": QPointF(50,100),
            "Client-B": QPointF(50,220),
            "Server-1": QPointF(350,100),
            "Server-2": QPointF(350,220),
        }

        self.draw_topology()

        ctrl = QHBoxLayout()
        layout.addLayout(ctrl)

        self.client = QComboBox()
        self.client.addItems(["Client-A","Client-B"])

        self.server = QComboBox()
        self.server.addItems(["Server-1","Server-2"])

        self.reqType = QComboBox()
        self.reqType.addItems(["GET","POST","DELETE"])

        btn = QPushButton("Send")
        btn.clicked.connect(self.send)

        reset = QPushButton("Reset")
        reset.clicked.connect(self.reset)

        ctrl.addWidget(self.client)
        ctrl.addWidget(self.server)
        ctrl.addWidget(self.reqType)
        ctrl.addWidget(btn)
        ctrl.addWidget(reset)

        self.metric = QLabel("Req:0 | Res:0 | Avg Latency:0 ms")
        layout.addWidget(self.metric)

        self.log = QTextEdit()
        layout.addWidget(self.log)

    def draw_topology(self):
        self.scene.clear()

        for n,p in self.pos.items():
            color = "#3b82f6" if "Client" in n else "#22c55e"
            self.scene.addItem(NodeItem(p.x(), p.y(), n, color))

        for c in ["Client-A","Client-B"]:
            for s in ["Server-1","Server-2"]:
                line = QGraphicsLineItem(
                    self.pos[c].x()+35, self.pos[c].y()+35,
                    self.pos[s].x()+35, self.pos[s].y()+35
                )
                line.setPen(QPen(QColor("#475569"), 1, Qt.DashLine))
                self.scene.addItem(line)

    def send(self):
        msg = Message(
            self.client.currentText(),
            self.server.currentText(),
            self.reqType.currentText(),
            "REQ"
        )

        self.req += 1
        self.log.append(f"[{msg.time}] REQ#{msg.id} {msg.sender}->{msg.receiver} ({msg.latency}ms)")

        packet = AnimatedPacket(
            self.pos[msg.sender]+QPointF(35,35),
            self.pos[msg.receiver]+QPointF(35,35),
            self.scene,
            "REQ",
            "#3b82f6",
            on_finish=lambda: self.respond(msg)
        )
        self.packets.append(packet)

    def respond(self, req):
        QTimer.singleShot(req.latency, lambda: self._send_response(req))

    def _send_response(self, req):
        msg = Message(req.receiver, req.sender, "OK", "RES")

        self.res += 1
        self.total_latency += (req.latency + msg.latency)
        avg = self.total_latency // self.res

        self.metric.setText(f"Req:{self.req} | Res:{self.res} | Avg:{avg} ms")
        self.log.append(f"[{msg.time}] RES#{msg.id} {msg.sender}->{msg.receiver} ({msg.latency}ms)")

        packet = AnimatedPacket(
            self.pos[msg.sender]+QPointF(35,35),
            self.pos[msg.receiver]+QPointF(35,35),
            self.scene,
            "RES",
            "#22c55e"
        )
        self.packets.append(packet)

    def reset(self):
        for p in self.packets:
            if p.scene():
                self.scene.removeItem(p)
        self.packets.clear()

        self.log.clear()
        self.req = self.res = self.total_latency = 0
        self.metric.setText("Req:0 | Res:0 | Avg Latency:0 ms")

# ================= PUB SUB =================
class PubSubTab(QWidget):
    def __init__(self):
        super().__init__()

        self.pub = 0
        self.deliv = 0
        self.packets = []

        layout = QVBoxLayout(self)

        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)
        layout.addWidget(self.view)

        self.pos = {
            "Publisher": QPointF(50,150),
            "Broker": QPointF(250,150),
            "Sub-A": QPointF(450,60),
            "Sub-B": QPointF(450,150),
            "Sub-C": QPointF(450,240),
        }

        self.draw_topology()

        ctrl = QHBoxLayout()
        layout.addLayout(ctrl)

        self.topic = QComboBox()
        self.topic.addItems(["sensor","event","notif"])

        btn = QPushButton("Publish")
        btn.clicked.connect(self.publish)

        reset = QPushButton("Reset")
        reset.clicked.connect(self.reset)

        ctrl.addWidget(self.topic)
        ctrl.addWidget(btn)
        ctrl.addWidget(reset)

        self.metric = QLabel("Published:0 | Delivered:0")
        layout.addWidget(self.metric)

        self.log = QTextEdit()
        layout.addWidget(self.log)

    def draw_topology(self):
        self.scene.clear()

        for n,p in self.pos.items():
            color = "#f59e0b" if n=="Broker" else "#22c55e"
            self.scene.addItem(NodeItem(p.x(), p.y(), n, color))

        line = QGraphicsLineItem(
            self.pos["Publisher"].x()+35, self.pos["Publisher"].y()+35,
            self.pos["Broker"].x()+35, self.pos["Broker"].y()+35
        )
        line.setPen(QPen(QColor("#475569"), 1, Qt.DashLine))
        self.scene.addItem(line)

        for sub in ["Sub-A","Sub-B","Sub-C"]:
            line = QGraphicsLineItem(
                self.pos["Broker"].x()+35, self.pos["Broker"].y()+35,
                self.pos[sub].x()+35, self.pos[sub].y()+35
            )
            line.setPen(QPen(QColor("#475569"), 1, Qt.DashLine))
            self.scene.addItem(line)

    def publish(self):
        topic = self.topic.currentText()

        self.pub += 1
        self.log.append(f"PUBLISH {topic}")

        packet = AnimatedPacket(
            self.pos["Publisher"]+QPointF(35,35),
            self.pos["Broker"]+QPointF(35,35),
            self.scene,
            "PUB",
            "#3b82f6",
            on_finish=lambda: self.distribute(topic)
        )
        self.packets.append(packet)

    def distribute(self, topic):
        for sub in ["Sub-A","Sub-B","Sub-C"]:
            latency = random.randint(100,300)
            QTimer.singleShot(latency,
                lambda s=sub, l=latency: self.deliver(s, topic, l))

    def deliver(self, sub, topic, latency):
        self.deliv += 1
        self.metric.setText(f"Published:{self.pub} | Delivered:{self.deliv}")
        self.log.append(f"Broker->{sub} [{topic}] ({latency}ms)")

        packet = AnimatedPacket(
            self.pos["Broker"]+QPointF(35,35),
            self.pos[sub]+QPointF(35,35),
            self.scene,
            "MSG",
            "#22c55e"
        )
        self.packets.append(packet)

    def reset(self):
        for p in self.packets:
            if p.scene():
                self.scene.removeItem(p)
        self.packets.clear()

        self.log.clear()
        self.pub = self.deliv = 0
        self.metric.setText("Published:0 | Delivered:0")

# ================= MAIN =================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Distributed System Simulator")
        self.resize(900,600)

        tabs = QTabWidget()
        tabs.addTab(RequestResponseTab(),"Request-Response")
        tabs.addTab(PubSubTab(),"Publish-Subscribe")

        self.setCentralWidget(tabs)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)

    w = MainWindow()
    w.show()

    sys.exit(app.exec_())