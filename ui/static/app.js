document.addEventListener("DOMContentLoaded", () => {
    // Check which page we are on and run the appropriate logic

    // --- LOGIC FOR CHAT PAGE (index.html) ---
    const chatForm = document.getElementById("chat-form");
    if (chatForm) {
        const chatInput = document.getElementById("chat-input");
        const chatWindow = document.getElementById("chat-window");
        const sendBtn = document.getElementById("send-btn");

        chatForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const query = chatInput.value.trim();
            if (!query) return;

            addMessageToWindow(query, "user");
            chatInput.value = "";
            sendBtn.disabled = true;
            
            // Add a "typing..." indicator for better UX
            const typingIndicator = addMessageToWindow("...", "ai");

            try {
                const response = await fetch("/api/query", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ query: query }),
                });

                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }

                const data = await response.json();
                
                // --- FIX 1: Correctly parse the agent's response object ---
                // The agent's final output is nested inside the tool's 'data_to_present' field.
                const agentResponseText = data.response?.response?.data_to_present || "Sorry, I received an unexpected response.";
                
                // Update the "typing..." message with the actual response
                typingIndicator.innerHTML = `<p>${agentResponseText.replace(/\n/g, '<br>')}</p>`;

            } catch (error) {
                console.error("Error fetching chat response:", error);
                typingIndicator.innerHTML = "<p>Sorry, I ran into an error. Please try again.</p>";
            } finally {
                sendBtn.disabled = false;
                chatInput.focus();
                chatWindow.scrollTop = chatWindow.scrollHeight;
            }
        });

        function addMessageToWindow(message, sender) {
            const messageDiv = document.createElement("div");
            messageDiv.className = `message ${sender}-message`;
            messageDiv.innerHTML = `<p>${message.replace(/\n/g, '<br>')}</p>`;
            chatWindow.appendChild(messageDiv);
            chatWindow.scrollTop = chatWindow.scrollHeight;
            return messageDiv; // Return the element so we can update it
        }
    }

    // --- LOGIC FOR REGISTER PAGE (register.html) ---
    const registerForm = document.getElementById("register-form");
    if (registerForm) {
        const addServiceBtn = document.getElementById("add-service-btn");
        const servicesList = document.getElementById("services-list");

        // 1. Add a new service block
        addServiceBtn.addEventListener("click", () => {
            const serviceTemplate = document.getElementById("service-template").content.cloneNode(true);
            const serviceBlock = serviceTemplate.querySelector(".service-block");
            
            serviceBlock.querySelector(".remove-service-btn").addEventListener("click", () => {
                serviceBlock.remove();
            });

            serviceBlock.querySelector(".service-type-select").addEventListener("change", handleServiceTypeChange);

            servicesList.appendChild(serviceTemplate);
        });

        // 2. Handle changing the service type to show correct fields
        function handleServiceTypeChange(event) {
            const select = event.target;
            const serviceType = select.value;
            const container = select.closest(".service-block").querySelector(".field-instances-container");
            container.innerHTML = ""; 

            if (!serviceType) return;

            const fieldsTemplateId = `fields-${serviceType}-template`;
            const fieldsTemplate = document.getElementById(fieldsTemplateId);

            if (fieldsTemplate) {
                const fieldsContent = fieldsTemplate.content.cloneNode(true);
                const addInstanceBtn = fieldsContent.querySelector(".btn-add-instance");
                if (addInstanceBtn) {
                    addInstanceBtn.addEventListener("click", () => handleAddInstance(serviceType, container));
                }
                container.appendChild(fieldsContent);
            }
        }

        // 3. Handle adding a new field_instance item (e.g., a new 'buy' product)
        function handleAddInstance(serviceType, container) {
            const instanceItemTemplateId = `instance-${serviceType}-item-template`;
            const itemTemplate = document.getElementById(instanceItemTemplateId);
            
            if (itemTemplate) {
                const itemContent = itemTemplate.content.cloneNode(true);
                const itemElement = itemContent.querySelector(".instance-item");
                
                itemElement.querySelector(".btn-remove-instance").addEventListener("click", () => {
                    itemElement.remove();
                });
                
                container.querySelector(".instance-items").appendChild(itemContent);
            }
        }
        
        // 4. Handle the final form submission
        registerForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const registerBtn = document.getElementById("register-submit-btn");
            registerBtn.disabled = true;
            registerBtn.textContent = "Registering...";

            let associateData = {
                name: registerForm.querySelector("#name").value,
                associate_description: registerForm.querySelector("#associate_description").value,
                image: registerForm.querySelector("#image").value,
                type: registerForm.querySelector("#type").value,
                location: registerForm.querySelector("#location").value,
                services: []
            };

            const serviceBlocks = registerForm.querySelectorAll(".service-block");

            serviceBlocks.forEach((block) => {
                const serviceType = block.querySelector("[name='service_type']").value;
                let serviceObj = {
                    associate_service_description: block.querySelector("[name='associate_service_description']").value,
                    service_type: serviceType,
                    field_instances: []
                };

                if (serviceType === "text_search") {
                    const isActive = block.querySelector("[name='active']")?.checked || false;
                    serviceObj.field_instances.push({ active: isActive });
                } else {
                    const itemBlocks = block.querySelectorAll(".instance-item");
                    itemBlocks.forEach(item => {
                        let instance = {};
                        item.querySelectorAll("input, select").forEach(input => {
                            if (input.name) {
                                let value = input.value;
                                if (input.type === 'number') value = parseFloat(value) || 0;
                                if (input.name === 'seats') value = value.split(',').map(s => s.trim());
                                instance[input.name] = value;
                            }
                        });
                        // --- FIX 2: Removed incorrect '__root__' wrapper ---
                        // This now sends a clean dictionary, matching the Pydantic RootModel.
                        serviceObj.field_instances.push(instance);
                    });
                }
                associateData.services.push(serviceObj);
            });
            
            console.log("Sending JSON payload:", JSON.stringify(associateData, null, 2));

            try {
                const response = await fetch("/api/register", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(associateData),
                });

                const result = await response.json();
                if (!response.ok) {
                    throw new Error(result.detail || "Registration failed");
                }
                
                console.log("Registration successful:", result);
                alert("Associate registered successfully!");
                window.location.href = "/";

            } catch (error) {
                console.error("Registration failed:", error);
                alert(`Registration failed: ${error.message}`);
            } finally {
                registerBtn.disabled = false;
                registerBtn.textContent = "Register Associate";
            }
        });
    }
});
