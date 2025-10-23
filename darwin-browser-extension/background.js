// DARWIN Browser Extension - Background Service Worker

chrome.runtime.onInstalled.addListener(() => {
    console.log('DARWIN Memory Assistant installed');
    
    // Set default settings
    chrome.storage.sync.set({
        apiUrl: 'https://api.agourakis.med.br/api/v1'
    });
});

// Handle messages from content scripts
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'saveSelection') {
        saveToMemory(request.text);
    }
});

async function saveToMemory(text) {
    const { apiUrl } = await chrome.storage.sync.get(['apiUrl']);
    
    try {
        const response = await fetch(`${apiUrl}/memory/save`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                content: text,
                title: `Saved from Claude.ai - ${new Date().toLocaleString()}`,
                domain: 'general',
                platform: 'browser_extension',
                tags: ['claude', 'browser']
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            chrome.notifications.create({
                type: 'basic',
                iconUrl: 'icon48.png',
                title: 'DARWIN Memory',
                message: `✅ Saved: ${data.conversation_id}`
            });
        } else {
            chrome.notifications.create({
                type: 'basic',
                iconUrl: 'icon48.png',
                title: 'DARWIN Memory',
                message: `❌ Error: ${data.detail || 'Failed to save'}`
            });
        }
    } catch (error) {
        chrome.notifications.create({
            type: 'basic',
            iconUrl: 'icon48.png',
            title: 'DARWIN Memory',
            message: `❌ Connection error: ${error.message}`
        });
    }
}

