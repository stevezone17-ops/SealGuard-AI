import type {ButtonHTMLAttributes,ReactNode} from "react";

export function Button({className="",...props}:ButtonHTMLAttributes<HTMLButtonElement>) {
  return <button className={"ui-button "+className} {...props}/>;
}

export function Status({children,state="neutral"}:{children:ReactNode;state?:"neutral"|"good"|"warning"|"critical"}) {
  return <span className={"ui-status ui-status-"+state}><span aria-hidden="true">●</span> {children}</span>;
}

export function Metric({label,value,source}:{label:string;value:ReactNode;source:string}) {
  return <div className="ui-metric"><dt>{label}</dt><dd>{value}</dd><p>{source}</p></div>;
}

export function EmptyState({title,children}:{title:string;children?:ReactNode}) {
  return <div className="ui-empty"><p>{title}</p>{children && <p className="ui-muted">{children}</p>}</div>;
}

export function DataTable({caption,headers,children}:{caption:string;headers:string[];children:ReactNode}) {
  return <div className="ui-table-scroll" role="region" aria-label={caption} tabIndex={0}>
    <table><caption>{caption}</caption><thead><tr>{headers.map(header=>
      <th scope="col" key={header}>{header}</th>)}</tr></thead><tbody>{children}</tbody></table>
  </div>;
}

export function ChartFrame({title,summary,children}:{title:string;summary:string;children:ReactNode}) {
  return <figure className="ui-chart"><figcaption>{title}</figcaption>{children}
    <p className="ui-muted">{summary}</p></figure>;
}
