// DARWIN Browser Extension - Content Script for Claude.ai

// Listen for messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'getSelection') {
        const selectedText = window.getSelection().toString();
        sendResponse({ text: selectedText });
    }
    
    if (request.action === 'showResults') {
        showSearchResults(request.results);
    }
});

// Show search results in Claude interface
function showSearchResults(results) {
    // Create results panel
    let resultsPanel = document.getElementById('darwin-results-panel');
    
    if (!resultsPanel) {
        resultsPanel = document.createElement('div');
        resultsPanel.id = 'darwin-results-panel';
        resultsPanel.style.cssText = `
            position: fixed;
            top: 60px;
            right: 20px;
            width: 400px;
            max-height: 600px;
            background: white;
            border: 2px solid #667eea;
            border-radius: 12px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            z-index: 10000;
            overflow-y: auto;
            padding: 20px;
        `;
        document.body.appendChild(resultsPanel);
    }
    
    // Build results HTML
    let html = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
            <h3 style="margin: 0; color: #667eea;">🔍 DARWIN Results</h3>
            <button id="darwin-close-btn" style="background: #dc3545; color: white; border: none; padding: 5px 10px; border-radius: 4px; cursor: pointer;">✕</button>
        </div>
    `;
    
    if (results.length === 0) {
        html += '<p style="color: #666;">No results found</p>';
    } else {
        results.forEach((result, index) => {
            html += `
                <div style="border-left: 3px solid #667eea; padding: 10px; margin-bottom: 15px; background: #f8f9fa; border-radius: 4px;">
                    <h4 style="margin: 0 0 8px 0; color: #333; font-size: 14px;">${index + 1}. ${result.title}</h4>
                    <div style="font-size: 11px; color: #666; margin-bottom: 8px;">
                        Domain: ${result.domain} | Score: ${result.score.toFixed(3)}
                    </div>
                    <div style="font-size: 13px; color: #444; line-height: 1.5;">
                        ${result.content.substring(0, 200)}${result.content.length > 200 ? '...' : ''}
                    </div>
                </div>
            `;
        });
    }
    
    resultsPanel.innerHTML = html;
    
    // Close button
    document.getElementById('darwin-close-btn').addEventListener('click', () => {
        resultsPanel.remove();
    });
}

// Add floating action button
function addFloatingButton() {
    const fab = document.createElement('button');
    fab.id = 'darwin-fab';
    fab.innerHTML = '🧠';
    fab.title = 'Save to DARWIN';
    fab.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        width: 60px;
        height: 60px;
        border-radius: 50%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        color: white;
        font-size: 28px;
        cursor: pointer;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        z-index: 9999;
        transition: transform 0.2s;
    `;
    
    fab.addEventListener('mouseenter', () => {
        fab.style.transform = 'scale(1.1)';
    });
    
    fab.addEventListener('mouseleave', () => {
        fab.style.transform = 'scale(1)';
    });
    
    fab.addEventListener('click', () => {
        const selectedText = window.getSelection().toString();
        if (selectedText) {
            chrome.runtime.sendMessage({ action: 'saveSelection', text: selectedText });
        } else {
            alert('Select some text first!');
        }
    });
    
    document.body.appendChild(fab);
}

// Initialize
if (window.location.hostname === 'claude.ai') {
    addFloatingButton();
    console.log('✅ DARWIN Memory Assistant loaded on Claude.ai');
}

