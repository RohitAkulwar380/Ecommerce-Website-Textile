import { useState } from 'react';
import './EditorialSplit.css';

/**
 * Editorial Split — Sonnette-inspired storytelling section
 * 50/50 layout: large lifestyle image + editorial text with brand story.
 */
export default function EditorialSplit() {
    const [activeTab, setActiveTab] = useState('Details');

    return (
        <section className="editorial theme-transition">
            <div className="editorial-inner">
                {/* Left: Image placeholder with gradient */}
                <div className="editorial-image">
                    <div className="editorial-image-inner" />
                </div>

                {/* Right: Editorial content */}
                <div className="editorial-content">
                    <span className="editorial-eyebrow">Our Philosophy</span>

                    <h2 className="editorial-headline editorial">
                        Each garment we create is unique, woven from the finest natural fibers.
                    </h2>

                    <div className="editorial-tabs">
                        {['Details', 'Materials', 'Impact'].map(tab => (
                            <button
                                key={tab}
                                className={`editorial-tab ${activeTab === tab ? 'active' : ''}`}
                                onClick={() => setActiveTab(tab)}
                            >
                                {tab}
                            </button>
                        ))}
                    </div>

                    <div className="editorial-tab-content">
                        {activeTab === 'Details' && (
                            <>
                                <p className="editorial-body">
                                    At LOOM, we believe clothing should be felt, not just seen.
                                    Every thread is selected for its texture, durability, and origin.
                                    We work directly with mills in Japan, Portugal, and India —
                                    sourcing organic cotton, heritage linen, and hand-spun wool that
                                    carries the story of its maker.
                                </p>
                                <ul className="editorial-facts">
                                    <li className="editorial-fact">
                                        <span className="fact-label">Origin</span>
                                        <span className="fact-value">Japan, Portugal, India</span>
                                    </li>
                                    <li className="editorial-fact">
                                        <span className="fact-label">Materials</span>
                                        <span className="fact-value">Organic Cotton, Linen, Wool</span>
                                    </li>
                                    <li className="editorial-fact">
                                        <span className="fact-label">Craft</span>
                                        <span className="fact-value">Hand-spun & Heritage Woven</span>
                                    </li>
                                </ul>
                            </>
                        )}

                        {activeTab === 'Materials' && (
                            <>
                                <p className="editorial-body">
                                    We prioritize natural, biodegradable fibers that age beautifully.
                                    Our linen is European Flax™ certified, growing without artificial irrigation.
                                    Our cotton is GOTS certified organic, ensuring no toxic pesticides are used.
                                    Every material is chosen to minimize environmental footprint while maximizing longevity.
                                </p>
                                <ul className="editorial-facts">
                                    <li className="editorial-fact">
                                        <span className="fact-label">Linen</span>
                                        <span className="fact-value">European Flax™ Certified</span>
                                    </li>
                                    <li className="editorial-fact">
                                        <span className="fact-label">Cotton</span>
                                        <span className="fact-value">100% GOTS Organic</span>
                                    </li>
                                    <li className="editorial-fact">
                                        <span className="fact-label">Wool</span>
                                        <span className="fact-value">RWS Certified Ethically Sourced</span>
                                    </li>
                                </ul>
                            </>
                        )}

                        {activeTab === 'Impact' && (
                            <>
                                <p className="editorial-body">
                                    Fashion is one of the world's most polluting industries. We're trying to change that.
                                    By producing in small batches, we eliminate deadstock waste.
                                    Our packaging is 100% recycled and recyclable. We offset the carbon footprint
                                    of every shipment, investing in reforestation projects worldwide.
                                </p>
                                <ul className="editorial-facts">
                                    <li className="editorial-fact">
                                        <span className="fact-label">Production</span>
                                        <span className="fact-value">Small Batch / Zero Waste</span>
                                    </li>
                                    <li className="editorial-fact">
                                        <span className="fact-label">Packaging</span>
                                        <span className="fact-value">Recycled & Plastic-Free</span>
                                    </li>
                                    <li className="editorial-fact">
                                        <span className="fact-label">Carbon</span>
                                        <span className="fact-value">100% Offset Shipping</span>
                                    </li>
                                </ul>
                            </>
                        )}
                    </div>
                </div>
            </div>
        </section>
    );
}
