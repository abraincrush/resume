/**
 * @file 主程序入口文件
 * @module index
 */

import AutoReply from './services/AutoReply.js';
import { CHAT_URL, RANDOM_RESPONSES } from './config/constants.js';
import { getRandomElement, wait } from './utils/helpers.js';

/**
 * 主函数,初始化自动回复并开始处理聊天
 * @async
 */
async function main() {
    const autoReply = new AutoReply();
    await autoReply.init();
    await autoReply.goto(CHAT_URL);

    while (true) {
        try {
            await processChats(autoReply);
        } catch (error) {
            console.debug(error.toString());
            await wait(10000);
        }
    }
}

// 存储已经下载过简历的候选人
const downloadedResumes = {};

/**
 * 处理聊天的主要逻辑
 * @async
 * @param {AutoReply} autoReply - AutoReply 实例
 */
async function processChats(autoReply) {
    await wait(2000);
    await clickTabs(autoReply);
    await filterMessages(autoReply);

    const candidateInfo = await getCandidateInfo(autoReply);

    // 检查候选人是否已经发过消息
    if (candidateInfo.isMessageSent) {

        // 检查简历是否已经下载过
        if (candidateInfo.id && !downloadedResumes[candidateInfo.id]) {
            await sendRandomResponse(autoReply);
            await downloadResume(autoReply);

            // 标记该候选人的简历已下载
            downloadedResumes[candidateInfo.id] = true;
            console.log(`简历已下载并记录：${candidateInfo.name} (${candidateInfo.id})`);
        } else {
            console.log(`简历已经下载过，跳过：${candidateInfo.name} (${candidateInfo.id})`);
        }
        return;
    }

    if (!isCandidateQualified(candidateInfo)) {
        return;
    }

    await sendInitialMessage(autoReply);
    await requestResume(autoReply);
}


/**
 * 点击聊天标签
 * @async
 * @param {AutoReply} autoReply - AutoReply 实例
 */
async function clickTabs(autoReply) {
    await autoReply.moveAndClickElement('.chat-filter-container .chat-label-item:nth-child(1)');
    await wait(500);
    await autoReply.moveAndClickElement('.chat-filter-container .chat-label-item:nth-child(2)');
}

/**
 * 过滤消息
 * @async
 * @param {AutoReply} autoReply - AutoReply 实例
 */
async function filterMessages(autoReply) {
    await autoReply.moveAndClickElement('.chat-message-filter > div > span:nth-child(2)');
}

/**
 * 获取候选人信息
 * @async
 * @param {AutoReply} autoReply - AutoReply 实例
 * @returns {Promise<Object>} 候选人信息对象
 */
async function getCandidateInfo(autoReply) {
    await autoReply.moveAndClickElement('.user-list .badge-count-common-less');
    await wait(1000);

    const hasVueNodeJsNodejs = await checkResumeForSkills(autoReply);

    // 获取候选人的信息
    return await autoReply.page.evaluate(evaluateCandidateInfo, hasVueNodeJsNodejs);
}

/**
 * 检查简历中是否包含Vue/Node.js/NodeJS
 * @async
 * @param {AutoReply} autoReply - AutoReply 实例
 * @returns {Promise<boolean>} 是否包含Vue/Node.js/NodeJS
 */
async function checkResumeForSkills(autoReply) {
    await autoReply.moveAndClickElement('.resume-btn-content > a');
    await wait(1000);
    
    const resumeContent = await autoReply.page.evaluate(() => {
        const resumeDialog = document.querySelector('.resume-container .boss-popup__content');
        return resumeDialog ? resumeDialog.textContent : '';
    });
    
    await autoReply.moveAndClickElement('.boss-popup__close > i');
    
    return resumeContent.toLowerCase().includes('vue') || 
           resumeContent.toLowerCase().includes('node.js') || 
           resumeContent.toLowerCase().includes('nodejs');
}

/**
 * 评估候选人信息
 * @param {boolean} hasVueNodeJsNodejs - 是否包含Vue/Node.js/NodeJS
 * @returns {Object} 候选人信息对象
 */
function evaluateCandidateInfo(hasVueNodeJsNodejs) {
    const baseInfo = document.querySelector('.item-base-info');
    if (!baseInfo) return { id: null, name: null, isGraduate: true, isUndergraduateOrMaster: true, isWomen: false, isMessageSent: false, hasVueNodeJsNodejs };

    // 获取候选人的姓名作为唯一 ID
    const candidateName = document.querySelector('.geek-name') ? document.querySelector('.geek-name').innerText : 'unknown';

    const textContent = baseInfo.textContent;
    const htmlContent = baseInfo.innerHTML;

    return {
        id: candidateName,  // 使用候选人的姓名作为唯一 ID
        name: candidateName,  // 候选人的姓名
        isGraduate: textContent.includes('25年') || textContent.includes('26年'),
        isUndergraduateOrMaster: textContent.includes('本科') || textContent.includes('硕士') || textContent.includes('博士'),
        isWomen: htmlContent.includes('icon-icon-women'),
        isMessageSent: Array.from(document.querySelectorAll('.item-myself .text span')).map(span => span.innerText).includes('你好'),
        hasVueNodeJsNodejs
    };
}

/**
 * 判断候选人是否符合条件
 * @param {Object} candidateInfo - 候选人信息对象
 * @returns {boolean} 是否符合条件
 */
function isCandidateQualified(candidateInfo) {
    const { isGraduate, isUndergraduateOrMaster, isWomen, hasVueNodeJsNodejs } = candidateInfo;
    const reasons = [];
    
    if (!isGraduate) reasons.push('不是应届生');
    if (!isUndergraduateOrMaster) reasons.push('不是本科或硕士或博士');
    if (isWomen) reasons.push('是女性');
    if (!hasVueNodeJsNodejs) reasons.push('简历中不包含Vue/Node.js/NodeJS');
    
    const isQualified = isGraduate && isUndergraduateOrMaster && hasVueNodeJsNodejs;
    console.debug(`判断结果: ${isQualified ? '继续' : '跳过'}, 原因: ${reasons.join('，')}`);
    
    return isQualified;
}

/**
 * 发送随机回复
 * @async
 * @param {AutoReply} autoReply - AutoReply 实例
 */
async function sendRandomResponse(autoReply) {
    await wait(1000 + Math.random() * 2000);
    await autoReply.sendMessage(getRandomElement(RANDOM_RESPONSES));
}

/**
 * 发送初始消息
 * @async
 * @param {AutoReply} autoReply - AutoReply 实例
 */
async function sendInitialMessage(autoReply) {
    await autoReply.sendMessage('你好');
    await wait(1000);
}

/**
 * 请求简历
 * @async
 * @param {AutoReply} autoReply - AutoReply 实例
 */
async function requestResume(autoReply) {
    await autoReply.moveAndClickElement('.operate-exchange-left span.operate-btn');
    await wait(500);
    await autoReply.moveAndClickElement('.toolbar-box-right .operate-exchange-left .boss-btn-primary');
}

/**
 * 下载简历的函数
 * @async
 * @param {AutoReply} autoReply - AutoReply 实例
 */
async function downloadResume(autoReply) {
        await autoReply.page.waitForSelector('.btn.resume-btn-file', { visible: true, timeout: 10000 });
        await autoReply.moveAndClickElement('.btn.resume-btn-file');
        await autoReply.page.waitForSelector('.attachment-resume-btns .popover.icon-content.popover-bottom:nth-child(3)', { visible: true, timeout: 10000 });
        await autoReply.moveAndClickElement('.attachment-resume-btns .popover.icon-content.popover-bottom:nth-child(3)');

    }


main().catch(console.error);
