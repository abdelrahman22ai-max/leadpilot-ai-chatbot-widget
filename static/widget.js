/**
 * LeadPilot AI Chatbot Widget Loader
 * Injects a floating lead capture chatbot into the host page.
 */
(function() {
    // 1. Identify Business ID and Host API
    const scriptTag = document.currentScript || document.querySelector('script[src*="widget.js"]');
    const businessId = scriptTag ? scriptTag.getAttribute('data-business-id') : 'demo';
    const apiHost = ''; // Empty string means relative to current domain (localhost:8000)

    // 2. Load Stylesheet Dynamically
    const cssUrl = `${apiHost}/static/widget.css`;
    if (!document.querySelector(`link[href="${cssUrl}"]`)) {
        const link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = cssUrl;
        document.head.appendChild(link);
    }

    // 3. Setup Session ID (Persistent within browser session)
    let sessionId = sessionStorage.getItem('leadpilot_session_id');
    if (!sessionId) {
        sessionId = 'lp_session_' + Math.random().toString(36).substring(2, 15);
        sessionStorage.setItem('leadpilot_session_id', sessionId);
    }

    // 4. Inject SVG Icons (Helper function)
    const icons = {
        chat: '<svg viewBox="0 0 24 24"><path d="M20 2H4c-1.1 0-1.99.9-1.99 2L2 22l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zM6 9h12v2H6V9zm8 5H6v-2h8v2zm4-6H6V6h12v2z"/></svg>',
        close: '<svg viewBox="0 0 24 24"><path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg>',
        bot: '<svg viewBox="0 0 24 24"><path d="M20 9V7c0-1.1-.9-2-2-2h-3c0-1.66-1.34-3-3-3S9 3.34 9 5H6c-1.1 0-2 .9-2 2v2c-1.66 0-3 1.34-3 3s1.34 3 3 3v4c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2v-4c1.66 0 3-1.34 3-3s-1.34-3-3-3zm-2 10H6V7h12v12zm-9-6c-.83 0-1.5-.67-1.5-1.5S8.17 10 9 10s1.5.67 1.5 1.5S9.83 13 9 13zm6 0c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5zm-5 3h4v2h-4z"/></svg>',
        send: '<svg viewBox="0 0 24 24"><path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/></svg>'
    };

    // 5. Build Widget DOM Structure
    const rootContainer = document.createElement('div');
    rootContainer.className = 'leadpilot-widget-root';
    rootContainer.id = 'leadpilot-root';

    rootContainer.innerHTML = `
        <!-- Chat Window -->
        <div class="leadpilot-window" id="leadpilot-window">
            <!-- Header -->
            <div class="leadpilot-header">
                <div class="leadpilot-header-info">
                    <div class="leadpilot-header-avatar">
                        ${icons.bot}
                        <div class="leadpilot-header-status"></div>
                    </div>
                    <div class="leadpilot-header-text">
                        <h4>BrightSmile AI Assistant</h4>
                        <p>Online now</p>
                    </div>
                </div>
                <button class="leadpilot-close-btn" id="leadpilot-close">
                    ${icons.close}
                </button>
            </div>
            
            <!-- Message List Area -->
            <div class="leadpilot-messages-area" id="leadpilot-messages">
                <!-- Bot Welcome Message -->
                <div class="leadpilot-msg-row leadpilot-msg-bot">
                    <div class="leadpilot-msg-avatar">${icons.bot}</div>
                    <div class="leadpilot-bubble">
                        <p>Hi! I’m the BrightSmile AI assistant. How can I help you today?</p>
                    </div>
                </div>
                
                <!-- Quick Action Chips -->
                <div class="leadpilot-chips-container" id="leadpilot-chips">
                    <button class="leadpilot-chip" data-query="Services">Services</button>
                    <button class="leadpilot-chip" data-query="Prices">Prices</button>
                    <button class="leadpilot-chip" data-query="Opening Hours">Opening Hours</button>
                    <button class="leadpilot-chip" data-query="Book Appointment">Book Appointment</button>
                </div>
            </div>

            <!-- Input Area -->
            <div class="leadpilot-input-area">
                <input type="text" class="leadpilot-chat-input-field" id="leadpilot-input" placeholder="Type your message..." />
                <button class="leadpilot-send-btn" id="leadpilot-send" title="Send message">
                    ${icons.send}
                </button>
            </div>
        </div>

        <!-- Chat Trigger Button -->
        <button class="leadpilot-trigger" id="leadpilot-trigger" title="Open chat">
            <span id="leadpilot-trigger-icon">${icons.chat}</span>
            <div class="leadpilot-badge"></div>
        </button>
    `;

    document.body.appendChild(rootContainer);

    // 6. DOM Elements Selection
    const triggerBtn = document.getElementById('leadpilot-trigger');
    const triggerIcon = document.getElementById('leadpilot-trigger-icon');
    const chatWindow = document.getElementById('leadpilot-window');
    const closeBtn = document.getElementById('leadpilot-close');
    const messagesArea = document.getElementById('leadpilot-messages');
    const chipsContainer = document.getElementById('leadpilot-chips');
    const inputField = document.getElementById('leadpilot-input');
    const sendBtn = document.getElementById('leadpilot-send');

    let isChatOpen = false;

    // 7. Toggle Chat Window
    function toggleChat() {
        isChatOpen = !isChatOpen;
        if (isChatOpen) {
            chatWindow.classList.add('leadpilot-open');
            triggerIcon.innerHTML = icons.close;
            // Focus input field on desktop
            setTimeout(() => inputField.focus(), 150);
        } else {
            chatWindow.classList.remove('leadpilot-open');
            triggerIcon.innerHTML = icons.chat;
        }
    }

    triggerBtn.addEventListener('click', toggleChat);
    closeBtn.addEventListener('click', toggleChat);

    // Expose toggler to window so host page CTA buttons can trigger it
    window.toggleLeadPilotChat = function(open = true) {
        if (open !== isChatOpen) {
            toggleChat();
        }
    };

    // 8. Messages Renderer
    function appendMessage(text, isUser = false) {
        // Remove quick chips container to insert message, we'll re-append it at the bottom
        const chips = document.getElementById('leadpilot-chips');
        if (chips) {
            chips.remove();
        }

        const msgRow = document.createElement('div');
        msgRow.className = `leadpilot-msg-row ${isUser ? 'leadpilot-msg-user' : 'leadpilot-msg-bot'}`;
        
        const avatarHtml = isUser ? '' : `<div class="leadpilot-msg-avatar">${icons.bot}</div>`;
        
        // Convert double linebreaks to paragraphs and simple list rendering
        let formattedText = text;
        if (!isUser) {
            // Convert markdown style bullet points to HTML bullets
            formattedText = text
                .replace(/\n-\s+(.+)/g, '<li>$1</li>')
                .replace(/((?:<li>.+<\/li>\s*)+)/g, '<ul>$1</ul>')
                .replace(/\n\n/g, '<br/><br/>');
        }

        msgRow.innerHTML = `
            ${avatarHtml}
            <div class="leadpilot-bubble">
                <p>${formattedText}</p>
            </div>
        `;
        
        messagesArea.appendChild(msgRow);
        
        // Re-append chips at the bottom
        if (chips) {
            messagesArea.appendChild(chips);
        }
        
        scrollToBottom();
    }

    function scrollToBottom() {
        messagesArea.scrollTop = messagesArea.scrollHeight;
    }

    // 9. Typing Indicator Renderer
    function showTypingIndicator() {
        const indicator = document.createElement('div');
        indicator.className = 'leadpilot-msg-row leadpilot-msg-bot';
        indicator.id = 'leadpilot-typing';
        indicator.innerHTML = `
            <div class="leadpilot-msg-avatar">${icons.bot}</div>
            <div class="leadpilot-bubble" style="padding: 4px;">
                <div class="leadpilot-typing-indicator">
                    <div class="leadpilot-typing-dot"></div>
                    <div class="leadpilot-typing-dot"></div>
                    <div class="leadpilot-typing-dot"></div>
                </div>
            </div>
        `;
        
        // Remove chips container temporarily
        const chips = document.getElementById('leadpilot-chips');
        if (chips) {
            chips.remove();
        }
        
        messagesArea.appendChild(indicator);
        if (chips) {
            messagesArea.appendChild(chips);
        }
        
        scrollToBottom();
    }

    function removeTypingIndicator() {
        const indicator = document.getElementById('leadpilot-typing');
        if (indicator) {
            indicator.remove();
        }
    }

    // 10. Inject Direct Lead Form Card
    function injectLeadForm() {
        // Check if there is already a form card
        if (document.getElementById('leadpilot-form')) return;

        // Remove quick chips container to insert form card, we'll re-append it at the bottom
        const chips = document.getElementById('leadpilot-chips');
        if (chips) {
            chips.remove();
        }

        const formCard = document.createElement('div');
        formCard.className = 'leadpilot-form-card';
        formCard.id = 'leadpilot-form';
        
        formCard.innerHTML = `
            <p class="leadpilot-form-card-title">Book a Consultation</p>
            <input type="text" class="leadpilot-form-input" id="lp-form-name" placeholder="Your Name" required />
            <input type="text" class="leadpilot-form-input" id="lp-form-contact" placeholder="Phone or Email" required />
            <select class="leadpilot-form-input leadpilot-form-select" id="lp-form-service">
                <option value="Teeth Whitening">Teeth Whitening</option>
                <option value="General Checkup">General Checkup</option>
                <option value="Teeth Cleaning">Teeth Cleaning</option>
                <option value="Dental Implants">Dental Implants</option>
                <option value="Emergency Dental Care">Emergency Dental Care</option>
                <option value="Invisalign Consultation">Invisalign Consultation</option>
            </select>
            <button class="leadpilot-form-btn" id="lp-form-submit">Send Request</button>
        `;
        
        messagesArea.appendChild(formCard);
        
        if (chips) {
            messagesArea.appendChild(chips);
        }
        
        scrollToBottom();

        // Bind form submit event
        document.getElementById('lp-form-submit').addEventListener('click', submitLeadForm);
    }

    // Submit Direct Lead Form
    function submitLeadForm() {
        const nameInput = document.getElementById('lp-form-name');
        const contactInput = document.getElementById('lp-form-contact');
        const serviceSelect = document.getElementById('lp-form-service');

        const name = nameInput.value.strip ? nameInput.value.strip() : nameInput.value.trim();
        const contact = contactInput.value.strip ? contactInput.value.strip() : contactInput.value.trim();
        const service = serviceSelect.value;

        if (!name || !contact) {
            alert('Please fill in both Name and Contact details.');
            return;
        }

        // Disable inputs and button
        nameInput.disabled = true;
        contactInput.disabled = true;
        serviceSelect.disabled = true;
        const submitBtn = document.getElementById('lp-form-submit');
        submitBtn.disabled = true;
        submitBtn.innerText = 'Submitting...';

        fetch(`${apiHost}/api/lead`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                business_id: businessId,
                name: name,
                email_or_phone: contact,
                service_needed: service,
                message: 'Submitted via inline widget form'
            })
        })
        .then(res => {
            if (!res.ok) throw new Error('API Error');
            return res.json();
        })
        .then(data => {
            // Remove form card
            document.getElementById('leadpilot-form').remove();
            
            // Render confirmation
            appendMessage(`Perfect. I have saved your request. The clinic team will contact you soon.`);
        })
        .catch(err => {
            console.error('Lead Capture Error:', err);
            alert('Something went wrong. Please try again or call the clinic.');
            // Re-enable form
            nameInput.disabled = false;
            contactInput.disabled = false;
            serviceSelect.disabled = false;
            submitBtn.disabled = false;
            submitBtn.innerText = 'Send Request';
        });
    }

    // 11. Send Chat Message to Backend
    function handleSend() {
        const text = inputField.value.trim();
        if (!text) return;

        // Clear input
        inputField.value = '';

        // Append User Message
        appendMessage(text, true);

        // Show typing indicator
        showTypingIndicator();

        // Call /api/chat
        fetch(`${apiHost}/api/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                business_id: businessId,
                message: text,
                session_id: sessionId
            })
        })
        .then(res => {
            if (!res.ok) throw new Error('API Error');
            return res.json();
        })
        .then(data => {
            removeTypingIndicator();
            appendMessage(data.reply);
        })
        .catch(err => {
            removeTypingIndicator();
            console.error('Chat API error:', err);
            appendMessage("I'm sorry, I'm having trouble connecting to the clinic server. Please check back later.");
        });
    }

    sendBtn.addEventListener('click', handleSend);
    inputField.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            handleSend();
        }
    });

    // 12. Quick Action Chips click events
    chipsContainer.addEventListener('click', function(e) {
        const chip = e.target.closest('.leadpilot-chip');
        if (!chip) return;

        const query = chip.getAttribute('data-query');
        
        if (query === 'Book Appointment') {
            // If user clicked Book Appointment, let's open the direct Lead Form Card!
            // This is visually intuitive and guarantees immediate lead collection.
            injectLeadForm();
        } else {
            // For other queries, send message to chat conversationally
            inputField.value = query;
            handleSend();
        }
    });
})();
