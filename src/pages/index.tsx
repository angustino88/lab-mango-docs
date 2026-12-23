import type { ReactNode } from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import styles from './index.module.css';

type Card = { title: string; audience: string; body: string; to: string; cta: string };

const mainRoles: Card[] = [
  {
    title: 'Lab Member',
    audience: 'Everyone',
    body: 'Book benches, manage your bookings, follow the dashboards and ask for help.',
    to: '/guides/lab-member',
    cta: 'Lab Member guide',
  },
  {
    title: 'Lab Coordinator',
    audience: 'Runs the lab',
    body: 'Approve bookings, look after spaces, equipment and keys, run audits, raise requisitions, handle tickets.',
    to: '/guides/lab-coordinator',
    cta: 'Lab Coordinator guide',
  },
  {
    title: 'Lab Administrator',
    audience: 'Owns the lab system',
    body: 'Approve requisitions and device profiles, import lab data, set up 5S audits and the Service Desk.',
    to: '/guides/lab-administrator',
    cta: 'Lab Administrator guide',
  },
];

const extraRoles: Card[] = [
  {
    title: 'Lab Storekeeper',
    audience: 'Extra role',
    body: 'Receive deliveries for every requisition that has been sent, and record loan returns.',
    to: '/guides/extra-roles/lab-storekeeper',
    cta: 'Lab Storekeeper guide',
  },
  {
    title: 'Lab Finance',
    audience: 'Extra role',
    body: 'Record expenses and payments, and read the finance report.',
    to: '/guides/extra-roles/lab-finance',
    cta: 'Lab Finance guide',
  },
];

const developer: Card = {
  title: 'Developer handbook',
  audience: 'Engineers',
  body: 'Architecture, design specs, conventions, API standards, feature specs and decisions for frontend and backend, synced from the code repositories.',
  to: '/developer',
  cta: 'Open the handbook',
};

function CardView({ card, wide = false }: { card: Card; wide?: boolean }) {
  return (
    <Link to={card.to} className={`${styles.card} ${wide ? styles.wide : ''}`}>
      <span className={styles.audience}>{card.audience}</span>
      <h2 className={styles.cardTitle}>{card.title}</h2>
      <p className={styles.cardBody}>{card.body}</p>
      <span className={styles.cta}>{card.cta} →</span>
    </Link>
  );
}

export default function Home(): ReactNode {
  const { siteConfig } = useDocusaurusContext();
  return (
    <Layout title="Home" description={siteConfig.tagline}>
      <main className={styles.main}>
        <header className={styles.hero}>
          <h1 className={styles.title}>Lab Mango documentation</h1>
          <p className={styles.lead}>
            How to use Lab Mango in your role, and how it is built. New here? Read{' '}
            <Link to="/guides/overview">What is Lab Mango</Link>, then{' '}
            <Link to="/guides/getting-started">Getting started</Link>. For everything the app can do, see{' '}
            <Link to="/guides/features">Features</Link>.
          </p>
        </header>

        <section aria-labelledby="guides-heading">
          <h2 id="guides-heading" className={styles.sectionTitle}>Guides by role</h2>
          <div className={styles.grid}>
            {mainRoles.map((card) => (
              <CardView key={card.title} card={card} />
            ))}
          </div>
        </section>

        <section aria-labelledby="extra-heading">
          <h2 id="extra-heading" className={styles.sectionTitle}>Extra roles</h2>
          <p className={styles.sectionLead}>
            One added duty for a Lab Coordinator or a Lab Administrator.{' '}
            <Link to="/guides/roles">Compare all roles</Link>.
          </p>
          <div className={styles.grid}>
            {extraRoles.map((card) => (
              <CardView key={card.title} card={card} />
            ))}
          </div>
        </section>

        <section aria-labelledby="dev-heading">
          <h2 id="dev-heading" className={styles.sectionTitle}>For developers</h2>
          <CardView card={developer} wide />
        </section>
      </main>
    </Layout>
  );
}
