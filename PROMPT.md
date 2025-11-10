# Interlocutor

We will work on the project called Interlocutor. Think of it as a more structured chatbot. 
Instead of the chatbot returning responses appropriate to user messages, Interlocutor will
conduct the conversation in stages.

Each stage has a goal. A goal can be:

* Collect certain data
* Confirm a decision (yes/no)
* Select between various alternatives
* Perform a computation (without interacting with the user)
* Present some data to user
* Etc

## Tech Stack

We will use the following:

* Python
* LangChain

## Design

The module will have the following classes:

* Session - representing the current conversation
* Stage - representing a single stage

Sketch out the structure of Stage and Session classes