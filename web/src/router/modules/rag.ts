const Layout = () => import("@/layout/index.vue");

export default {
  path: "/rag",
  name: "RagManagement",
  component: Layout,
  redirect: "/rag/index",
  meta: {
    icon: "ep/data-analysis",
    title: "RAG 数据管理",
    rank: 13
  },
  children: [
    {
      path: "/rag/index",
      name: "RagManagementPage",
      component: () => import("@/views/platform/rag/index.vue"),
      meta: {
        title: "RAG 数据管理"
      }
    }
  ]
} satisfies RouteConfigsTable;
