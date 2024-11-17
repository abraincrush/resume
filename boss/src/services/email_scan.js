import imaps from 'imap-simple';  // 引入 imap-simple 库
import { simpleParser } from 'mailparser';  // 引入 mailparser 库，用于解析邮件
import fs from 'fs';
import path from 'path';

// 配置邮箱的 IMAP 信息
const config = {
  imap: {
    user: '15180063176@bupt.edu.cn',  // 替换为你的北邮邮箱
    password: 'Zjqzh-0419',  // 替换为你的邮箱密码
    host: 'imap.bupt.edu.cn',
    port: 993,
    tls: true,
    authTimeout: 3000
  }
};

// 简历保存文件夹
const resumeFolder = path.join(__dirname, 'resumes/');
if (!fs.existsSync(resumeFolder)) {
  fs.mkdirSync(resumeFolder);
}

// 扫描邮箱并下载简历的函数
async function scanEmailForResumes() {
  try {
    // 连接到 IMAP 服务器
    const connection = await imaps.connect({ imap: config.imap });

    // 打开收件箱
    await connection.openBox('INBOX');

    // 搜索所有未读邮件
    const searchCriteria = ['UNSEEN'];  // 搜索未读邮件
    const fetchOptions = { bodies: ['HEADER', 'TEXT', ''], struct: true };

    const messages = await connection.search(searchCriteria, fetchOptions);

    for (const item of messages) {
      const allParts = imaps.getParts(item.attributes.struct);

      for (const part of allParts) {
        if (part.disposition && part.disposition.type.toUpperCase() === 'ATTACHMENT') {
          const attachment = await connection.getPartData(item, part);

          // 保存简历附件
          const filename = part.disposition.params.filename;
          const filepath = path.join(resumeFolder, filename);

          fs.writeFileSync(filepath, attachment);
          console.log(`简历已下载: ${filename}`);
        }
      }

      // 标记邮件为已读
      await connection.addFlags(item.attributes.uid, ['\\Seen']);
    }

    // 关闭连接
    connection.end();
  } catch (error) {
    console.error('邮箱扫描出错: ', error);
  }
}

// 定时任务，每 10 分钟扫描一次邮箱
setInterval(() => {
  console.log('开始扫描邮箱...');
  scanEmailForResumes();
}, 600000);  // 600000 毫秒 = 10 分钟
