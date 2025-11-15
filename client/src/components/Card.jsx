import { useState } from "react";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { oneLight } from "react-syntax-highlighter/dist/esm/styles/prism";
import { CaretDownIcon, CaretUpIcon } from "../icons";

const Card = ({ match }) => {
  const [showHTML, setShowHTML] = useState(false);

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4 shadow-sm text-sm w-full flex flex-col gap-y-2 font-serif">
      <div className="flex">
      <p>{match?.content}</p>
      <div className="min-w-20 h-fit p-1 text-xs flex items-center justify-center rounded-lg bg-green-300">{(parseFloat(match?.match_score) * 100).toFixed(0)}% Match</div>
      </div>
      <div
        onClick={() => setShowHTML(!showHTML)}
        className="flex items-center text-xs text-blue-900 font-bold cursor-pointer w-fit"
      >
        &lt;/&gt;
        <span className="ml-1">Show HTML</span>
        {showHTML ? (
          <CaretUpIcon className="size-3 ml-1" />
        ) : (
          <CaretDownIcon className="size-3 ml-1" />
        )}
      </div>
      {showHTML && (
        <SyntaxHighlighter
          language="html"
          style={oneLight}
          codeTagProps={{
            style: {
              whiteSpace: "pre-wrap",
              wordBreak: "break-all",
            },
          }}
          customStyle={{
            borderRadius: "0.25rem",
            maxHeight: "100px",
            backgroundColor: "#f8fafc",
          }}
        >
          {match?.html_content || ""}
        </SyntaxHighlighter>
      )}
    </div>
  );
};
export default Card;
