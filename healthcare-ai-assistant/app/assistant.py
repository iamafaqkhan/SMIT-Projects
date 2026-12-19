import json

from app.prompt import SYSTEM_PROMPT
from app.ai.client import client, MODEL
from app.ai.doctor_search import find_doctors_semantically

from app.tools import (
    read_json,
    write_json,
    get_available_slots,
    book_appointment,
    get_clinic_information,
    get_doctor_clinic,
    get_patient_appointments,
    cancel_appointment
)

# Functions available to the AI
tools = [
    {
        "type": "function",
        "function": {
            "name": "search_doctors",
            "description": (
                "Find doctors using semantic search. "
                "Pass the user's original request or description "
                "of the type of doctor they need. "
                "Do not convert it into an exact specialization keyword."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The user's natural-language doctor search request."
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_available_slots",
            "description": "Get available appointment slots for a doctor.",
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_id": {
                        "type": "integer"
                    }
                },
                "required": ["doctor_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "book_appointment",
            "description": (
                "Book an appointment only after explicit user confirmation."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_id": {"type": "integer"},
                    "slot_id": {"type": "integer"},
                    "patient_name": {"type": "string"},
                    "patient_phone": {"type": "string"}
                },
                "required": [
                    "doctor_id",
                    "slot_id",
                    "patient_name",
                    "patient_phone"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_clinic_information",
            "description": (
                "Get clinic name, address, and phone number "
                "using its clinic ID."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "clinic_id": {
                        "type": "integer"
                    }
                },
                "required": ["clinic_id"]
            }
        }
    },
    {
    "type": "function",
    "function": {
        "name": "get_doctor_clinic",
        "description": "Find the clinic where a doctor works using the doctor's ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "doctor_id": {
                    "type": "integer"
                }
            },
            "required": ["doctor_id"]
        }
    }
    },
    {
    "type": "function",
    "function": {
        "name": "get_patient_appointments",
        "description": "Retrieve all confirmed appointments for a patient using their phone number.",
        "parameters": {
            "type": "object",
            "properties": {
                "patient_phone": {
                    "type": "string"
                }
            },
            "required": ["patient_phone"]
        }
    }
},
{
    "type": "function",
    "function": {
        "name": "cancel_appointment",
        "description": (
            "Cancel a confirmed appointment belonging to a patient. "
            "Only cancel after the patient explicitly confirms."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "appointment_id": {
                    "type": "integer"
                },
                "patient_phone": {
                    "type": "string"
                }
            },
            "required": ["appointment_id", "patient_phone"]
        }
    }
}
]


# Execute AI function calls
def execute_tool(name, arguments):

    print("\nTool called:", name)
    print("Arguments:", arguments)

    args = json.loads(arguments)

    if name == "search_doctors":

        result = find_doctors_semantically(args["query"])

    elif name == "get_available_slots":

        result = get_available_slots(**args)

    elif name == "book_appointment":

        result = book_appointment(**args)

    elif name == "get_clinic_information":

        result = get_clinic_information(**args)

    elif name == "get_doctor_clinic":
        result = get_doctor_clinic(**args)

    elif name == "get_patient_appointments":

        result = get_patient_appointments(**args)

    elif name == "cancel_appointment":

        result = cancel_appointment(**args)

    else:

        result = {"error": "Unknown function"}

    print("Tool result:", result)

    return result


# Chat with AI assistant
def chat_with_assistant(message, session_id):

    conversations = read_json("conversations.json")

    # Load previous conversation
    history = conversations.get(session_id, [])

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *history,
        {"role": "user", "content": message}
    ]

    while True:

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        # Return final AI response
        if not assistant_message.tool_calls:

            reply = assistant_message.content or ""

            messages.append({
                "role": "assistant",
                "content": reply
            })

            # Save conversation history
            conversations[session_id] = messages[1:]

            write_json("conversations.json", conversations)

            return reply

        # Save assistant tool calls in conversation
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # Execute requested tools
        for call in assistant_message.tool_calls:

            result = execute_tool(
                call.function.name,
                call.function.arguments
            )

            # Send tool result back to AI
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result)
            })