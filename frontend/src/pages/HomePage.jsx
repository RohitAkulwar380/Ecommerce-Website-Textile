import Navbar from '../components/Navbar';
import Hero from '../components/Hero';
import CategoryStrip from '../components/CategoryStrip';
import FeaturedProducts from '../components/FeaturedProducts';
import EditorialSplit from '../components/EditorialSplit';
import BestSellers from '../components/BestSellers';
import Footer from '../components/Footer';
import ScrollToTop from '../components/ScrollToTop';

export default function HomePage() {
    return (
        <div className="app">
            <Navbar />
            <main>
                <Hero />
                <CategoryStrip />
                <FeaturedProducts />
                <EditorialSplit />
                <BestSellers />
            </main>
            <Footer />
            <ScrollToTop />
        </div>
    );
}
