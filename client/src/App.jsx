import { useCallback, useState } from "react";
import axios from "axios";
import { ToastContainer, toast } from "react-toastify";
import Card from "./components/Card";
import { SearchIcon, Spinner, WebIcon } from "./icons";

const App = () => {
  const [matches, setMatches] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSubmit = useCallback((e) => {
    e.preventDefault();
    const fromData = new FormData(e.target);
    const data = Object.fromEntries(fromData.entries());
    const { url, query } = data;
    if (!url || !query) {
      toast.warn("Please enter both URL and Query");
      return;
    }
    async function fetchData() {
      setLoading(true);
      try {
        const { data } = await axios.post("/api/v1/search", {
          url,
          query,
        });
        setMatches(data.matches);
      } catch (error) {
        toast.error(
          error.response?.data?.error || "An unknown error occurred."
        );
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  return (
    <>
      <ToastContainer
        pauseOnHover={true}
        position="top-center"
        className={"text-sm"}
      />
      <main className="flex flex-col gap-y-6 items-center min-h-screen py-16 bg-slate-100">
        <header className="flex flex-col items-center w-full lg:w-[calc(100vw/2)]">
          <h1 className="text-xl font-bold">Website Content Search</h1>
          <p className="text-sm text-slate-500">
            Search through website content with precision
          </p>
        </header>
        <section className="flex flex-col grow gap-y-3 w-full lg:w-[calc(100vw/2)]">
          <form
            className="flex flex-col gap-y-3 px-4 w-full"
            onSubmit={handleSubmit}
          >
            <div className="flex border border-gray-300 h-10 rounded-lg text-sm">
              <div className="size-8 min-w-8 flex items-center justify-center text-gray-500">
                <WebIcon className="size-5" />
              </div>
              <input
                type="text"
                name="url"
                className="w-full pe-2 rounded-lg outline-0"
                placeholder="Enter your website URL"
              />
            </div>
            <div className="flex border border-gray-300 h-10 rounded-lg text-sm">
              <div className="size-8 min-w-8 flex items-center justify-center text-gray-500">
                <SearchIcon className="size-5" />
              </div>
              <input
                type="text"
                name="query"
                className="w-full pe-2 rounded-lg outline-0"
                placeholder="Enter your search query"
              />
              <button
                type="submit"
                disabled={loading}
                className="w-28 text-white m-0.5 ms-0 flex items-center justify-center rounded-lg bg-blue-600 hover:bg-blue-700 cursor-pointer transition-all disabled:bg-blue-400 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <>
                    <Spinner className="animate-spin mr-2 h-4 w-4" />
                    <span>Submit</span>
                  </>
                ) : (
                  "Submit"
                )}
              </button>
            </div>
          </form>
          <div className="px-2 flex flex-col gap-1 grow">
            {matches?.length > 0 &&
              matches.map((match, index) => {
                return <Card key={index} match={match} />;
              })}
          </div>
        </section>
      </main>
    </>
  );
};
export default App;
