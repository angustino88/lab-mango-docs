import type { ComponentProps } from 'react';
import OriginalImg from '@theme-original/MDXComponents/Img';

/**
 * Screenshots (`.webp`) get a frame and open at full size. A Markdown link around the image cannot do this:
 * with `trailingSlash: true` Docusaurus adds a slash to the file's address, which the server does not find.
 */
export default function Img(props: ComponentProps<'img'>) {
  const src = props.src ?? '';
  // The bundler inlines very small images as data: addresses, which browsers do not open as a page.
  if (src.startsWith('data:image/webp')) return <span className="screenshot"><OriginalImg {...props} /></span>;
  if (!/\.webp(#|$)/.test(src)) return <OriginalImg {...props} />;
  return (
    <a className="screenshot" href={src.split('#')[0]} target="_blank" rel="noopener" title="Open at full size">
      <OriginalImg {...props} />
    </a>
  );
}
