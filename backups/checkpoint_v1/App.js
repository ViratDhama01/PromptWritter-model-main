import React, { useState, useRef, useEffect } from 'react';
import { Sparkles, Copy, X, Terminal, GripHorizontal } from 'lucide-react';
import './App.css';

function App() {
    const [input, setInput] = useState('');
    const [result, setResult] = useState('');
    const [loading, setLoading] = useState(false);
    const [maxLength, setMaxLength] = useState(300);
    const [titleSize, setTitleSize] = useState(120);
    const [showOutput, setShowOutput] = useState(false);

    // Refs for Animation State (to access fresh values inside requestAnimationFrame)
    const loadingRef = useRef(loading);
    const typingIntensityRef = useRef(0);
    const lastTypeTimeRef = useRef(Date.now());

    // Sync loading state to ref
    useEffect(() => {
        loadingRef.current = loading;
    }, [loading]);

    // Resizing Logic
    const titleRef = useRef(null);
    const isResizing = useRef(false);
    const lastY = useRef(0);

    // Wave Animation Logic
    const canvasRef = useRef(null);

    useEffect(() => {
        const canvas = canvasRef.current;
        const ctx = canvas.getContext('2d');
        let animationFrameId;
        let time = 0;
        let currentSpeed = 0.02; // Internal speed state for smoothing

        const resizeCanvas = () => {
            canvas.width = canvas.offsetWidth;
            canvas.height = canvas.offsetHeight;
        };
        window.addEventListener('resize', resizeCanvas);
        resizeCanvas();

        const draw = () => {
            // Determine Target Speed
            let targetSpeed = 0.02; // Base idle speed

            if (loadingRef.current) {
                targetSpeed = 0.2; // Fast generation speed
            } else {
                // Decay typing intensity over time
                if (typingIntensityRef.current > 0) {
                    typingIntensityRef.current *= 0.95; // Decay factor
                    if (typingIntensityRef.current < 0.001) typingIntensityRef.current = 0;
                }
                targetSpeed += typingIntensityRef.current;
            }

            // Smoothly interpolate current speed to target
            currentSpeed += (targetSpeed - currentSpeed) * 0.1;

            time += currentSpeed;

            ctx.clearRect(0, 0, canvas.width, canvas.height);

            // Green Wave
            ctx.beginPath();
            ctx.strokeStyle = `rgba(0, 255, 157, ${0.3 + currentSpeed})`; // Brighten with speed
            ctx.lineWidth = 2;
            for (let x = 0; x < canvas.width; x++) {
                // Frequency and Amplitude modulation based on speed
                const freq = 0.01 + (currentSpeed * 0.05);
                const amp = 30 + (currentSpeed * 100);
                const y = Math.sin(x * freq + time) * amp + Math.sin(x * (freq * 2) + time * 2) * (amp * 0.3) + canvas.height / 2;
                ctx.lineTo(x, y);
            }
            ctx.stroke();

            // Red Wave
            ctx.beginPath();
            ctx.strokeStyle = `rgba(255, 50, 50, ${0.3 + currentSpeed})`;
            ctx.lineWidth = 2;
            for (let x = 0; x < canvas.width; x++) {
                const freq = 0.015 + (currentSpeed * 0.05);
                const amp = 25 + (currentSpeed * 80);
                const y = Math.cos(x * freq + time * 1.5) * amp + Math.cos(x * (freq * 0.7) + time) * (amp * 0.5) + canvas.height / 2;
                ctx.lineTo(x, y);
            }
            ctx.stroke();

            animationFrameId = requestAnimationFrame(draw);
        };
        draw();

        return () => {
            window.removeEventListener('resize', resizeCanvas);
            cancelAnimationFrame(animationFrameId);
        };
    }, []);

    useEffect(() => {
        const handleMouseMove = (e) => {
            if (!isResizing.current) return;
            const deltaY = e.clientY - lastY.current;
            setTitleSize(prev => Math.min(Math.max(prev + deltaY * 0.5, 40), 300));
            lastY.current = e.clientY;
        };

        const handleMouseUp = () => {
            isResizing.current = false;
            document.body.style.cursor = 'default';
        };

        window.addEventListener('mousemove', handleMouseMove);
        window.addEventListener('mouseup', handleMouseUp);
        return () => {
            window.removeEventListener('mousemove', handleMouseMove);
            window.removeEventListener('mouseup', handleMouseUp);
        };
    }, []);

    const startResize = (e) => {
        isResizing.current = true;
        lastY.current = e.clientY;
        document.body.style.cursor = 'ns-resize';
    };

    const handleInputChange = (e) => {
        setInput(e.target.value);

        // Calculate typing speed
        const now = Date.now();
        const timeDiff = now - lastTypeTimeRef.current;
        lastTypeTimeRef.current = now;

        // Add to intensity based on speed (faster typing = smaller timeDiff = more intensity)
        // Cap the boost per keystroke
        const boost = Math.min(0.05, 10 / (timeDiff + 1));
        typingIntensityRef.current = Math.min(typingIntensityRef.current + boost, 0.15); // Cap max typing speed effect
    };

    const handleGenerate = async () => {
        if (!input.trim()) return;
        setLoading(true);
        try {
            const response = await fetch('http://localhost:5001/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    input,
                    max_length: maxLength
                })
            });
            const data = await response.json();
            setResult(data.result || data.error);
            setShowOutput(true);
        } catch (error) {
            setResult('Error: Connection to Neural Core Failed.');
            setShowOutput(true);
        }
        setLoading(false);
    };

    const handleCopy = () => {
        if (!result) return;
        navigator.clipboard.writeText(result);
    };

    return (
        <div className="tech-container">
            {/* Resizable Title Section */}
            <div className="title-area">
                <canvas ref={canvasRef} className="wave-canvas"></canvas>
                <div className="title-wrapper">
                    <h1
                        ref={titleRef}
                        className="resizable-title glass-text"
                        style={{ fontSize: `${titleSize}px` }}
                    >
                        LEXICA
                    </h1>
                    <span className="slogan-text">NEURAL PROMPT ENGINEERING</span>
                    <div
                        className="resize-handle"
                        onMouseDown={startResize}
                        title="Drag to resize"
                    >
                        <GripHorizontal size={24} />
                    </div>
                </div>
            </div>

            {/* Control Panel */}
            <div className="control-panel">
                <div className="panel-header">
                    <span>SYSTEM STATUS: ONLINE</span>
                    {/* Version text removed for minimal aesthetic */}
                </div>

                <div className="panel-content">
                    <div className="input-section">
                        <textarea
                            value={input}
                            onChange={handleInputChange}
                            placeholder="ENTER DIRECTIVE..."
                            className="tech-input"
                            spellCheck="false"
                        />
                    </div>

                    <div className="controls-section">
                        <div className="control-group">
                            <div className="control-label">
                                <span>OUTPUT LENGTH</span>
                                <span>{maxLength} TOKENS</span>
                            </div>
                            <input
                                type="range"
                                min="50"
                                max="1000"
                                value={maxLength}
                                onChange={(e) => setMaxLength(Number(e.target.value))}
                                className="tech-slider"
                            />
                        </div>

                        <button
                            onClick={handleGenerate}
                            disabled={loading || !input.trim()}
                            className="tech-button"
                        >
                            {loading ? 'PROCESSING...' : (
                                <>
                                    <Terminal size={18} />
                                    EXECUTE
                                </>
                            )}
                        </button>
                    </div>
                </div>
            </div>

            {/* Output Overlay */}
            {showOutput && (
                <div className="output-overlay">
                    <div className="output-terminal">
                        <div className="terminal-header">
                            <span className="terminal-title">OUTPUT</span>
                            <div className="flex gap-4">
                                <button onClick={handleCopy} className="close-button" title="COPY">
                                    <Copy size={18} />
                                </button>
                                <button onClick={() => setShowOutput(false)} className="close-button" title="CLOSE">
                                    <X size={24} />
                                </button>
                            </div>
                        </div>
                        <div className="terminal-content custom-scrollbar">
                            {result}
                        </div>
                    </div>
                </div>
            )}

            {/* Footer */}
            <div className="footer">
                <span>Made by ❤️ Virat Dhama</span>
            </div>
        </div>
    );
}

export default App;
