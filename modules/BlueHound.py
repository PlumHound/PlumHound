from neo4j import GraphDatabase

#######################################################
#
# Change the variable below to reflect your environment
#
#######################################################

neodb="bolt://localhost:7687"
neouser="neo4j"
neopass="neo4jj"

# End of config

def analyzepath(fneodb, fneouser, fneopass, startnode, endnode):
    query = """MATCH p=shortestpath((n {name: $snode})-[*1..]->(m {name: $enode}))
        UNWIND relationships(p) as relToOmit
        OPTIONAL MATCH path = shortestPath((n)-[*1..]->(m))
        WHERE none(rel in relationships(path) WHERE rel = relToOmit)
        WITH path, relToOmit
        WHERE path IS NULL
        RETURN startNode(relToOmit).name as snode, endNode(relToOmit).name as enode, type(relToOmit) as rel, id(relToOmit) as relId"""
    graph = GraphDatabase.driver(fneodb, auth=(fneouser, fneopass))   # auth=(user,pass), not user=/password=
    with graph.session() as session:
        result = session.run(query, snode=startnode, enode=endnode)
        records = list(result)          # consume INSIDE the with-block
    graph.close()                        # close the driver when done
    if records:
        for record in records:           # iterate, not .forward()/.current
            print("Removing the relationship", record["rel"], "between",
                  record["snode"], "and", record["enode"], "breaks the path!")
    else:
        print("There is no path between startnode and endnode")
    
def getpaths(fneodb,fneouser,fneopass,startnode,endnode):
    # This function will get the shortest paths from StarNode and EndNode
    # First we initiate our graph
    graph = GraphDatabase.driver(fneodb, auth=(fneouser,fneopass))
    # Test if we received a label or 2 nodes and build the query accordingly
    if startnode == "User" or startnode == "Group" or startnode == "Computer":
        nodetype=startnode
        query='MATCH p=ShortestPath((n:%s)-[*1..]->(m:Group)) WHERE m.name STARTS WITH "DOMAIN ADMINS@" AND n <> m RETURN p' % (nodetype)
    else:
        query='MATCH p=ShortestPath((n {name: "%s"})-[*1..]->(m {name: "%s"})) WHERE n <> m RETURN p' % (startnode,endnode)
    with graph.session() as session:
        paths = session.run(query)
        records = list(paths)          # consume inside the with
    graph.close()
    if not records:
        print("-------No Path--------")
    # Extract the starting & ending node of each paths and send them to be analyzed
    for record in records:
        path = record["p"]
        snode = path.start_node["name"]
        enode = path.end_node["name"]
        print ("---------------------------------------------------------------------")
        print ("Analyzing paths between", snode, "and", enode)
        print ("---------------------------------------------------------------------")
        analyzepath(fneodb,fneouser,fneopass,snode,enode)



def find_busiest_path(fneodb,fneouser,fneopass,param,number):
    # This function counts how many principals have the same path
    # The goal is to find the path(s) which give the most users a path and focus on it to remediate
    graph = GraphDatabase.driver(fneodb, auth=(fneouser,fneopass))
    #ucount[0] = "a"
    if param.lower() == "all":
        query_shortpath="""MATCH p=allShortestPaths((n)-[*1..]->(m:Group)) where m.name starts with "DOMAIN ADMINS" and n<>m RETURN p"""
    else:
        query_shortpath="""MATCH p=ShortestPath((n)-[*1..]->(m:Group)) where m.name starts with "DOMAIN ADMINS" and n<>m RETURN p"""
    
    with graph.session() as session:
        records = list(session.run(query_shortpath))   # materialize inside with

    if not records:
        print ("---------------------------------------------------------------------")
        print("There is no ShortestPath")
        print ("---------------------------------------------------------------------")

    x=0
    ucount=[]

    for record in records:
        path = record["p"]
        snode = path.start_node["name"]
        query_count_user = """match p=shortestpath((s)-[*1..]->(d:Group))
where s.name = $snode and d.name starts with "DOMAIN ADMINS" and s<>d
unwind (NODES(p)) as pathNodes
match (pathNodes) where labels(pathNodes) = ["Base", "Group"]
with pathNodes as grp
match (grp)<-[:MemberOf*1..]-(u:User)
return count(distinct(u))"""
        with graph.session() as s:         # fresh session for the count
            rec = s.run(query_count_user, snode=snode).single()
            nb_user = rec[0] if rec and rec[0] is not None else 0
        ucount.append([nb_user, snode])
    
    ucount.sort(key=lambda x: x[0], reverse=True)
    i=0
    nb_paths=int(number)
    while i<nb_paths and i < len(ucount):
        print(ucount[i])
        i=i+1
    return (ucount)


def main():
    # Nothing here as this code should be used with Plumhound : https://github.com/PlumHound/PlumHound
    pass

if __name__ == "__main__":
    main()
