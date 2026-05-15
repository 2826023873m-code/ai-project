// ========================
// 全局变量
let chats = JSON.parse(localStorage.getItem("chats") || "[]");
let currentChatId = chats.length ? chats[chats.length - 1].id : null;

// 获取元素
const chatBox = document.getElementById("chat-box");
const messageInput = document.getElementById("message");
const sendBtn = document.getElementById("send-btn");
const newChatBtn = document.getElementById("new-chat");

// ========================
// 保存 chats
function saveChats() {
    localStorage.setItem("chats", JSON.stringify(chats));
}

// ========================
// 创建新聊天
function createNewChat() {
    const id = Date.now();
    const chat = { id: id, title: "新聊天", messages: [] };
    chats.push(chat);
    currentChatId = id;
    renderChatList();
    chatBox.innerHTML = "";
    saveChats();
}

// ========================
// 渲染聊天列表（带重命名/删除）
function renderChatList() {
    const chatList = document.getElementById("chat-list");
    chatList.innerHTML = "";
    chats.forEach(chat => {
        const div = document.createElement("div");
        div.className = "chat-item";
        div.innerText = chat.title;
        div.onclick = () => switchChat(chat.id);

        // 重命名按钮
        const renameBtn = document.createElement("button");
        renameBtn.className = "rename-btn";
        renameBtn.innerText = "✎";
        renameBtn.onclick = e => {
            e.stopPropagation();
            const newName = prompt("请输入新的聊天标题", chat.title);
            if (newName) {
                chat.title = newName;
                saveChats();
                renderChatList();
            }
        };

        // 删除按钮
        const deleteBtn = document.createElement("button");
        deleteBtn.className = "delete-btn";
        deleteBtn.innerText = "✖";
        deleteBtn.onclick = e => {
            e.stopPropagation();
            if (confirm("确定删除这个聊天吗？")) {
                chats = chats.filter(c => c.id !== chat.id);
                saveChats();
                if (currentChatId === chat.id) {
                    if (chats.length) currentChatId = chats[0].id;
                    else currentChatId = null;
                    chatBox.innerHTML = "";
                }
                renderChatList();
            }
        };

        div.appendChild(renameBtn);
        div.appendChild(deleteBtn);
        chatList.appendChild(div);
    });
}

// ========================
// 切换聊天
function switchChat(id) {
    currentChatId = id;
    const chat = chats.find(c => c.id === id);
    chatBox.innerHTML = "";
    chat.messages.forEach(msg => addMessage(msg.text, msg.sender));
}

// ========================
// 添加消息
function addMessage(text, sender) {
    if (!text) return;

    const message = document.createElement("div");
    message.className = `message ${sender}`;

    const avatar = document.createElement("img");
    avatar.className = "avatar";
    avatar.src = sender === "user" ? "/static/user.png" : "/static/ai.png";

    const bubble = document.createElement("div");
    bubble.className = "message-content";
    bubble.innerHTML = marked.parse(text);

    bubble.querySelectorAll('pre code').forEach(block => hljs.highlightElement(block));

    message.appendChild(avatar);
    message.appendChild(bubble);
    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;

    const chat = chats.find(c => c.id === currentChatId);
    if (chat) {
        chat.messages.push({ sender, text });
        saveChats();
    }

    return message;
}

// ========================
// 添加流式AI消息（带Loading）
function addTypingMessage() {
    const message = document.createElement("div");
    message.className = "message ai";

    const avatar = document.createElement("img");
    avatar.className = "avatar";
    avatar.src = "/static/ai.png";

    const bubble = document.createElement("div");
    bubble.className = "message-content";
    bubble.innerHTML = '<span class="loading"><span></span><span></span><span></span></span>';

    message.appendChild(avatar);
    message.appendChild(bubble);
    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;

    return { message, bubble };
}

// ========================
// 发送消息（流式输出）
async function sendMessage() {
    const text = messageInput.value.trim();
    if (!text || currentChatId === null) return;

    addMessage(text, "user");
    messageInput.value = "";
    messageInput.focus();

    const { message: aiMessage, bubble } = addTypingMessage();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: text })
        });
        const data = await response.json();
        const reply = data.reply;

        bubble.innerHTML = "";

        let index = 0;
        const interval = setInterval(() => {
            if (index < reply.length) {
                bubble.innerHTML = marked.parse(reply.slice(0, index + 1));
                bubble.querySelectorAll('pre code').forEach(block => hljs.highlightElement(block));
                index++;
                chatBox.scrollTop = chatBox.scrollHeight;
            } else {
                clearInterval(interval);
                const chat = chats.find(c => c.id === currentChatId);
                if (chat) {
                    chat.messages.push({ sender: "ai", text: reply });
                    saveChats();
                }
            }
        }, 20);
    } catch (err) {
        bubble.innerHTML = "出错啦：" + err.message;
    }
}

// ========================
// 事件绑定
sendBtn.addEventListener("click", sendMessage);
messageInput.addEventListener("keydown", e => { if (e.key === "Enter") sendMessage(); });
newChatBtn.addEventListener("click", createNewChat);

// ========================
// 初始化
if (chats.length) {
    renderChatList();
    switchChat(currentChatId);
} else {
    createNewChat();
}