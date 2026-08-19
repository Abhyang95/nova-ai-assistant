


function getToolIcon(tool) {

    switch (tool) {

        case "web_search":
            return "🔎";

        case "get_weather":
            return "🌤️";

        case "calculate":
            return "🧮";

        case "python_analysis":
            return "🐍";

        case "api_request":
            return "🌐";

        default:
            return "🔧";
    }
}


function getToolName(tool) {

    switch (tool) {

        case "web_search":
            return "Web Search";

        case "get_weather":
            return "Weather";

        case "calculate":
            return "Calculator";

        case "python_analysis":
            return "Python Analysis";

        case "api_request":
            return "API Request";

        default:
            return tool;
    }
}


export default function ToolExecution({
    events = [],
}) {

    if (!events.length) {
        return null;
    }


    return (

        <div className="space-y-2 mt-3">

            {events.map(
                (event, index) => {

                    const toolName =
                        getToolName(
                            event.tool
                        );

                    const icon =
                        getToolIcon(
                            event.tool
                        );


                    if (
                        event.type ===
                        "tool_start"
                    ) {

                        return (

                            <div
                                key={index}
                                className="
                                    flex
                                    items-center
                                    gap-3
                                    rounded-xl
                                    border
                                    border-zinc-200
                                    dark:border-zinc-800
                                    bg-zinc-50
                                    dark:bg-zinc-900
                                    px-4
                                    py-3
                                    text-sm
                                "
                            >

                                <span className="text-lg">
                                    {icon}
                                </span>


                                <div className="flex-1">

                                    <div className="
                                        font-medium
                                        text-zinc-800
                                        dark:text-zinc-200
                                    ">
                                        Using {toolName}
                                    </div>

                                    <div className="
                                        text-xs
                                        text-zinc-500
                                        dark:text-zinc-400
                                        mt-1
                                    ">
                                        Working...
                                    </div>

                                </div>


                                <div className="
                                    w-4
                                    h-4
                                    border-2
                                    border-zinc-400
                                    border-t-transparent
                                    rounded-full
                                    animate-spin
                                " />

                            </div>
                        );
                    }


                    return (

                        <div
                            key={index}
                            className="
                                flex
                                items-center
                                gap-3
                                rounded-xl
                                border
                                border-emerald-200
                                dark:border-emerald-900
                                bg-emerald-50
                                dark:bg-emerald-950/30
                                px-4
                                py-3
                                text-sm
                            "
                        >

                            <span className="text-lg">
                                {icon}
                            </span>


                            <div>

                                <div className="
                                    font-medium
                                    text-emerald-800
                                    dark:text-emerald-300
                                ">
                                    {toolName}
                                </div>

                                <div className="
                                    text-xs
                                    text-emerald-700
                                    dark:text-emerald-400
                                ">
                                    Completed
                                </div>

                            </div>

                        </div>
                    );
                }
            )}

        </div>
    );
}